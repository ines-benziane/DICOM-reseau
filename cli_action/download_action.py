from core.controller import DicomController
from core.search_criteria import SearchCriteria
from utils.select_download_data_utils import select_download_data, controller
from utils.get_criteria_utils import get_criteria 

class DownloadAction:
    def execute(self, patient_id):
        criteria = SearchCriteria(patient_id=patient_id)
        studies = controller.find(criteria)
        if len(studies) > 1 :
            select_download_data()
        select_download_data()
        
        # 2. Si plusieurs études → demander choix
        # 3. Récupérer les séries de l'étude choisie
        # 4. Afficher les séries disponibles
        # 5. User choisit les séries
        # 6. Télécharger