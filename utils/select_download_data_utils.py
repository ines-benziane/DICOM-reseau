from utils.colors import red, green, yellow, blue
from core.get_data import GetData
from utils.app_instance import controller
from config.constants import UserActions, Messages, Defaults, Symbols
from domain.entities import Study
import time 


def download_data(filtered_series):
    download_choice = input(f"\n{blue(Messages.START_DOWNLOAD)}")
    if download_choice.lower() == 'y':
        for serie in filtered_series:
            # success = controller.get(serie.SeriesInstanceUID)
            # just for UI :
            success = controller.get("series", serie.SeriesInstanceUID)
            # time.sleep(1)
            print(green(Symbols.SUCCESS) if success else red(Symbols.FAILURE))

def show_series(descriptions, all_series, unique_descriptions):
    for idx, desc in enumerate(unique_descriptions, 1):
        matching_series = [s for s in all_series if s.get('SeriesDescription', '') == desc]
        
        total_images = 0
        series_count = len(matching_series)
        
        for serie in matching_series:
            num_images = getattr(serie, 'NumberOfSeriesRelatedInstances', 0)
            if num_images:
                total_images += int(num_images)
        
        print(f"  [{green(idx)}] {desc} ({series_count} series, {total_images} images)")
    
    print(f"  [{yellow('0')}] {Messages.BACK_TO_STUDY}") 
    print(f"\n {Messages.WHICH_DESCRIPTIONS}")
    selection = input(Messages.ENTER_DESCRIPTIONS)
    return selection

def filter_series_by_description(all_series):
    descriptions = set() 
    for serie in all_series:
        desc = serie.get('SeriesDescription', 'N/A')
        if desc != 'N/A': descriptions.add(desc)
    if not descriptions: return all_series
    unique_descriptions = list(descriptions)

    print(f"\n{blue(Messages.AVAILABLE_SERIES)}")
    while True:
        selection = show_series(descriptions, all_series, unique_descriptions)
        if selection.strip() == '0': return UserActions.BACK
        if selection is None or selection.strip() == '0': 
            return UserActions.BACK

        try:
            indices = [int(x.strip()) - 1 for x in selection.split(',')]
            selected_descriptions = [unique_descriptions[i] for i in indices if 0 <= i < len(unique_descriptions)]

            filtered_series = []
            for serie in all_series:
                if serie.get('SeriesDescription', '') in selected_descriptions: filtered_series.append(serie)
            return filtered_series

        except (ValueError, IndexError):
            print(red(Messages.INVALID_FORMAT))

# def select_data(selection):
#     indices = [int(x.strip()) for x in selection.split(',')]
#     selected_studies = controller.select_studies_by_index(indices)
    
#     all_series = []
#     for study in selected_studies:
#         series = controller.get_series_for_study(study.StudyInstanceUID)
#         all_series.extend(series)
#     return all_series

def select_data(selection, level = None):
    if level == "series":
        indices = [int(x.strip()) for x in selection.split(',')]
        selected_studies = controller.select_studies_by_index(indices)
        
        all_series = []
        for study in selected_studies:
            series = controller.get_series_for_study(study.StudyInstanceUID)
            all_series.extend(series)
        return all_series
    
    elif level == "study":
        indices = [int(x.strip()) for x in selection.split(',')]
        selected_studies = controller.select_studies_by_index(indices)
        
        all_series = []
        for study in selected_studies:
            series = controller.get_series_for_study(study.StudyInstanceUID)
            all_series.extend(series)
        return all_series
    else : #UI
        indices = [int(x.strip()) for x in selection.split(',')]
        selected_studies = controller.select_studies_by_index(indices)
        
        all_series = []
        for study in selected_studies:
            series = controller.get_series_for_study(study.StudyInstanceUID)
            all_series.extend(series)
        return all_series
    
def select_download_data(level = None):
    while True:
        print(f"\n{Messages.WHICH_STUDIES}")
        selection = input(Messages.ENTER_INDICES)
        
        try:
            all_series = select_data(selection, level)
            filtered_series = filter_series_by_description(all_series)

            if filtered_series == "BACK" or len(filtered_series) == 0:
                print(yellow(f"\n{Messages.RETURNING_TO_SELECTION}"))
                continue
            
            print(f"\n{len(filtered_series)} {Messages.SERIES_SELECTED}")
            for serie in filtered_series:
                print(f"  - {serie.get('SeriesDescription', 'N/A')}") #get de Python
            download_data(filtered_series)
            return
        except ValueError:
            print(red(f"{Messages.INVALID_INPUT}"))
