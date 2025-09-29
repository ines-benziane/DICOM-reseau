from core.search_criteria import SearchCriteria
from utils.colors import red, green, yellow, blue
from utils.app_instance import controller
from config.constants import Messages

def show_search_menu():
    print("╔══════════════════════════════════════════════════════╗")
    print("║ How would you like to search the data?               ║")
    print("║ Please choose one of the following options:          ║")
    print("║                                                      ║")
    print("║   1 - patient_name                                   ║")
    print("║   2 - patient_id                                     ║")
    print("║   3 - date                                           ║")
    print("║   4 - study_uid                                      ║")
    print("║   5 - study_description                              ║")
    print("║   6 - series_number                                  ║")
    print("╚══════════════════════════════════════════════════════╝")
    return input(Messages.ENTER_CHOICE).strip().lower()

def get_search_field():
    options = {
        "1": "patient_name",
        "2": "patient_id",
        "3": "date",
        "4": "study_uid",
        "5": "study_description",
        "6": "series_number",
        "patient_name": "patient_name",
        "patient_id": "patient_id",
        "date": "date",
        "study_uid": "study_uid",
        "study_description": "study_description",
        "series_number": "series_number"
    }

    while True:
        choice = show_search_menu()
        if choice in options:
            field = options[choice]
            print(f"\n {Messages.SELECTION} {field}\n")
            return field
        else:
            print(f"\n{Messages.INVALID_INPUT}\n")

def get_search_criteria():
    """Create a SearchCriteria object based on user input"""
    search_field = get_search_field()
    value = input(f"{Messages.ENTER_VALUE} '{search_field}': ").strip()
    criteria_kwargs = {search_field: value}
    return SearchCriteria(**criteria_kwargs)

def search_and_display(criteria):
    """Apply seach and display results"""
    print(blue(f"\n{Messages.SEARCHING}{criteria}...\n"))
    results = controller.find(criteria)

    if not results:
        print(red(Message.NO_RESULTS))
        print()
        return None
        
    print(green(f"{len(results)} {Messages.RESULTS_FOUND}\n"))
    for idx, result in enumerate(results, 1):
        print(f"[{green(idx)}] {result}")
        print()
    return results

def get_criteria():
    """Main interface to search data"""
    while True:
        criteria = get_search_criteria()
        results = search_and_display(criteria)
        
        if results:
            return results 
        print()
        