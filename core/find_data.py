from abc import ABC, abstractmethod
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Tuple
import logging

from pydicom.dataset import Dataset
from .search_criteria import SearchCriteria
from pynetdicom import AE, evt
from pynetdicom.sop_class import (
    PatientRootQueryRetrieveInformationModelFind,
    StudyRootQueryRetrieveInformationModelFind
)
import logging 
from utils.colors import red, green, yellow, blue

logger = logging.getLogger(__name__)

class FindData:
    SUCCESS_STATUS = 0x0000
    PENDING_STATUS = 0xFF00
    PATIENT_LEVEL = "PATIENT" 
    STUDY_LEVEL = "STUDY"
    SERIES_LEVEL = "SERIES"

    def __init__(self, config, ae_factory=None):
        self.config = config
        self.ae_factory = ae_factory if ae_factory is not None else self._default_ae_factory
        self._setup_ae()

    def _default_ae_factory(self):
        """Default factory"""
        return AE(ae_title=self.config.CALLING_AET)

    def _setup_ae(self):
        """Configure Application Entity"""
        self.ae = self.ae_factory()
        self.ae.add_requested_context(PatientRootQueryRetrieveInformationModelFind)
        self.ae.add_requested_context(StudyRootQueryRetrieveInformationModelFind)

    def _establish_connection(self) -> bool:
        """DICOM connection"""
        self.assoc = self.ae.associate(
            self.config.HOST,
            self.config.PORT,
            ae_title=self.config.CALLED_AET, 
        )
        return self.assoc.is_established
    
    def _execute_search(self, query_dataset) -> list :
        """Execute C-FIND and handle responses"""
        responses = self.assoc.send_c_find(query_dataset, self.sop_class)
        results = []
        for status, identifier in responses:
            if status and status.Status == self.PENDING_STATUS:
                    results.append(identifier)
                    # self._display_result(identifier)
            elif status and status.Status == self.SUCCESS_STATUS:
                break
        self.assoc.release()
        return results

    # def _display_result(self, identifier):
    #     patient_name = getattr(identifier, 'PatientName', 'N/A')
    #     patient_id = getattr(identifier, 'PatientID', 'N/A')
    #     study_date = getattr(identifier, 'StudyDate', 'N/A')
    #     study_desc = getattr(identifier, 'StudyDescription', 'N/A')
    #     print("-" * 60)
    #     print(f"Patient: {green(patient_name)} | ID: {patient_id}")
    #     print(f"Date: {study_date} | Description: {study_desc}")
    #     print("-" * 60)

    def _build_query_dataset(self, search_criteria: SearchCriteria, query_level: str):
        """Build dataset request"""
        ds = Dataset()
        ds.QueryRetrieveLevel = query_level
        
        ds.PatientID = getattr(search_criteria, 'patient_id', '') or ''
        ds.PatientName = getattr(search_criteria, 'patient_name', '') or ''
        ds.StudyInstanceUID = getattr(search_criteria, 'study_uid', '') or ''
        ds.StudyDate = getattr(search_criteria, 'date', '') or ''
        ds.StudyDescription = getattr(search_criteria, 'study_description', '') or ''
      
        series_number = getattr(search_criteria, 'series_number', None)
        ds.SeriesNumber = series_number or ''

        for element in ds :
            print(blue(element))

        ds.PatientID = ds.PatientID if hasattr(ds, 'PatientID') else ''
        
        return ds
    
    def search_data(self, search_criteria: SearchCriteria) -> list:
        """Main entry point"""
        query_level, info_model = search_criteria.determine_query_level()
        
        if info_model == "PATIENT_ROOT":
            self.sop_class = PatientRootQueryRetrieveInformationModelFind
        else:
            self.sop_class = StudyRootQueryRetrieveInformationModelFind
            
        try:
            if self._establish_connection():
                query_dataset = self._build_query_dataset(search_criteria, query_level)
                return self._execute_search(query_dataset)
            return []
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            return []

    def get_series_for_study(self, study_instance_uid, patient_id=None):
        """Retrieve all series of a study"""
        ds = Dataset()
        ds.QueryRetrieveLevel = "SERIES"
        ds.StudyInstanceUID = study_instance_uid
        
        ds.SeriesInstanceUID = ''
        ds.SeriesDescription = ''
        ds.SeriesNumber = ''
        ds.Modality = ''
        ds.NumberOfSeriesRelatedInstances = ''
        
        self.sop_class = StudyRootQueryRetrieveInformationModelFind
        
        try:
            if self._establish_connection():
                return self._execute_search(ds)
            return []
        except Exception as e:
            logger.error(f"Series search failed: {str(e)}")
            return []

    
    
    def get_study(self, study_instance_uid, patient_id=None):
        """Retrieve a study"""
        ds = Dataset()
        ds.QueryRetrieveLevel = "STUDY"
        ds.StudyInstanceUID = study_instance_uid
        
        # ds.SeriesInstanceUID = ''
        # ds.SeriesDescription = ''
        # ds.SeriesNumber = ''
        # ds.Modality = ''
        # ds.NumberOfSeriesRelatedInstances = ''
        
        self.sop_class = StudyRootQueryRetrieveInformationModelFind
        
        try:
            if self._establish_connection():
                return self._execute_search(ds)
            return []
        except Exception as e:
            logger.error(f"Series search failed: {str(e)}")
            return []