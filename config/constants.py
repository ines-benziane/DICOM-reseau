class UserActions:
    BACK = "BACK"
    
class Messages:
    
    BACK_TO_STUDY = "Back to study selection"
    SELECTION = "You selected: "
    START_DOWNLOAD = "Start download? (y/n): "
    AVAILABLE_SERIES = "Available series descriptions:"
    WHICH_STUDIES = "Which studies do you want to retrieve?"
    WHICH_DESCRIPTIONS = "Which descriptions do you want to download?"
    RETURNING_TO_SELECTION = "Returning to study selection..."
    SERIES_SELECTED = "series selected for download:"
    ENTER_INDICES = "Enter index numbers (comma-separated, e.g., 1,3,5): "
    ENTER_VALUE = "> Enter value for "
    ENTER_DESCRIPTIONS = "Enter description numbers (comma-separated, e.g., 1,3) or 0 to go back: "
    ENTER_CHOICE = "> Enter your choice (name or number): "
    INVALID_FORMAT = "Invalid format. Please enter numbers separated by commas (e.g., 1,3,5) or 0 to go back."
    INVALID_INPUT = "Invalid input format, try again"
    SEARCHING = "Searching for "
    NO_RESULTS = "No results found."
    RESULTS_FOUND = "result(s) found:"
    
    DOWNLOAD_OPTIONS = "Download options:"
    DOWNLOAD_ALL_STUDY = "Download entire study"
    DOWNLOAD_BY_SERIES = "Download by series descriptions"
    CHOOSE_DOWNLOAD_TYPE = "Choose download type (1-2) or 0 to go back: "
    DOWNLOADING_ENTIRE_STUDY = "Downloading entire study..."
    
class Defaults:
    NO_DESCRIPTION = "N/A"
    
class Symbols:
    SUCCESS = "✓ Downloaded"
    FAILURE = "✗ Failed"