from pathlib import Path
from pydicom import Dataset
from pynetdicom import AE, evt, StoragePresentationContexts, AllStoragePresentationContexts, build_role
from pynetdicom.sop_class import StudyRootQueryRetrieveInformationModelGet, MRImageStorage, MRSpectroscopyStorage
from pydicom.uid import ExplicitVRLittleEndian, ImplicitVRLittleEndian
from pseudonymization.controller import DicomPseudonymizer
import logging

logger = logging.getLogger(__name__)

class GetData:
    MAX_CONTEXTS = 127
    SUCCESS_STATUS = 0x0000
    
    def __init__(self, output_dir, config, query_level, ae_factory=None):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.config = config
        self.ae_factory = ae_factory if ae_factory is not None else self._default_ae_factory
        self._setup_ae()
        self.pseudonymizer = DicomPseudonymizer()
        if query_level == "study":
            self.query_level = "STUDY"
        elif query_level == "series":
            self.query_level = "SERIES"
    def _default_ae_factory(self):
        """Default factory - injection"""
        return AE(ae_title=self.config.CALLING_AET)

    def _setup_ae(self):
        """Configure Application Entity"""
        self.ae = self.ae_factory()
        self.ae.requested_contexts = StoragePresentationContexts[:self.MAX_CONTEXTS]

        self.ae.add_requested_context(StudyRootQueryRetrieveInformationModelGet)
        self.ae.add_requested_context(MRSpectroscopyStorage)
        self.ae.add_supported_context(MRImageStorage, ExplicitVRLittleEndian)
        self.ae.add_supported_context(MRSpectroscopyStorage, ImplicitVRLittleEndian)
        self.role_mr_image = build_role(MRImageStorage, scp_role=True)
        self.role_mr_spectro = build_role(MRSpectroscopyStorage, scp_role=True)

    def _establish_connection(self):
        """DICOM Connection"""
        handlers = [(evt.EVT_C_STORE, self._handle_store)]
        self.scp = self.ae.start_server(("", 0), block=False, evt_handlers=handlers)
        
        ext_neg = [self.role_mr_image, self.role_mr_spectro]
        self.assoc = self.ae.associate(
            self.config.HOST, 
            self.config.PORT, 
            ae_title=self.config.CALLED_AET, 
            ext_neg=ext_neg, 
            evt_handlers=handlers
        )
        return self.assoc.is_established

    def _execute_retrieval(self):
        """C-GET execution and handle responses"""
        ds = self._build_query_dataset()
        responses = self.assoc.send_c_get(ds, StudyRootQueryRetrieveInformationModelGet)
        
        for status, _ in responses:
            if status and status.Status == self.SUCCESS_STATUS:
                break
        
        self.assoc.release()
        logger.info(f"Retrieval completed: {self.files_received} file(s)")
        return self.files_received > 0

    def _build_query_dataset(self):
        """Build dataset request"""
        ds = Dataset()
        ds.QueryRetrieveLevel = self.query_level
        if self.query_level == "SERIES" : 
            ds.SeriesInstanceUID = self.target_uid
        elif self.query_level == "STUDY" : 
            ds.StudyInstanceUID = self.target_uid
        return ds
        

    def _handle_store(self, event):
        """Handle incoming DICOM store request"""
        logger.info("Received DICOM image")
        ds = self.pseudonymizer.pseudonymize_file(event.dataset)
        # ds = event.dataset
        ds.file_meta = event.file_meta
        if ds.SeriesInstanceUID == self.target_uid:
                series_dir = self.output_dir / ds.SeriesInstanceUID
                series_dir.mkdir(exist_ok=True)
                
                filename = f"{ds.SOPInstanceUID}.dcm"
                self._save_dicom_file(ds, filename, series_dir)
                self.files_received += 1
        else:
            logger.warning(f"Image ignored (different series): {ds.SeriesInstanceUID}")

        # if self.query_level == "SERIES":
        #     if ds.SeriesInstanceUID == self.target_uid:
        #         series_dir = self.output_dir / ds.SeriesInstanceUID
        #         series_dir.mkdir(exist_ok=True)
                
        #         filename = f"{ds.SOPInstanceUID}.dcm"
        #         self._save_dicom_file(ds, filename, series_dir)
        #         self.files_received += 1
        #     else:
        #         logger.warning(f"Image ignored (different series): {ds.SeriesInstanceUID}")

        # elif self.query_level == "STUDY":
        #     if ds.StudyInstanceUID == self.target_uid:
        #         series_dir = self.output_dir / ds.SeriesInstanceUID
        #         series_dir.mkdir(exist_ok=True)
                
        #         filename = f"{ds.SOPInstanceUID}.dcm"
        #         self._save_dicom_file(ds, filename, series_dir)
        #         self.files_received += 1
        #     else:
        #         logger.warning(f"Image ignored (different study): {ds.StudyInstanceUID}")
        
        return self.SUCCESS_STATUS

    def retrieve_data(self, instance_uid):
        """Principal entry point"""
        self.target_uid = instance_uid
        self.files_received = 0
        
        try:
            if self._establish_connection():
                return self._execute_retrieval()
            return False
        except Exception as e:
            logger.error(f"Retrieval failed: {str(e)}")
            return False
                
    def _save_dicom_file(self, dataset, filename, target_dir=None):
        """Centralise and save"""
        if target_dir is None:
            target_dir = self.output_dir
        filepath = target_dir / filename
        dataset.save_as(filepath, write_like_original=False)
        logger.info(f"File received: {filename}")