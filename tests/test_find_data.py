from core.controller import DicomController  
from core.search_criteria import SearchCriteria
from tests.test_connection import test_connection
from utils.colors import red, green, yellow, blue
from pynetdicom import debug_logger


def test_find_connection():
    if not test_connection():
        print(yellow("Pas de connexion PACS - skip test find"))
        return
        
    controller = DicomController("tmp2")
    try:
        results = controller.find(SearchCriteria(patient_name="RIGLER^Louis"))
        print(green(f"Find OK: {len(results)} résultats"))
    except Exception as e:
        print(red(f"Find KO: {e}"))

# if __name__ == "__main__":
#     # test_find_logic()
#     test_find_connection()