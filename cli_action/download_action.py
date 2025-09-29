from core.controller import DicomController
from core.search_criteria import SearchCriteria
from utils.select_download_data_utils import select_download_data, controller
from utils.get_criteria_utils import get_criteria 
from core.find_data import FindData
from config.server_config import TelemisConfig

find = FindData(TelemisConfig)

class DownloadAction:
    def __init__(self, criteria, instance_uid, level):
        self.criteria = criteria
        self.instance_uid= instance_uid
        self.level = level

    def execute(self):
        results = controller.find(self.criteria)
        for study_dataset in results:
            study_uid = study_dataset.StudyInstanceUID
            controller.get(self.level, study_uid)
