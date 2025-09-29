from core.search_criteria import SearchCriteria
from pynetdicom import debug_logger
from utils.colors import red, green, yellow, blue
from utils.select_download_data_utils import select_download_data
from utils.get_criteria_utils import get_criteria 
from utils.app_instance import controller
import signal 
import sys
import argparse
from cli_action.download_action import DownloadAction
import time


# debug_logger()

def signal_handler(sig, frame):
    print('\nExiting...')
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def main():
    if len(sys.argv) == 1:
        get_criteria()
        select_download_data()
    elif len(sys.argv) > 1 :
        parser = argparse.ArgumentParser()
        parser.add_argument("action", help = "Enter 'search' to find study, 'download' to get study, 'find_and_get' for both")
        parser.add_argument("search_field", help ="indicates which field will be used for the research : 1: patient_name, 2: patient_id, 3: date, 4: study_uid, patient_name: patient_name, patient_id: patient_id, date: date, study_uid: study_uid")
        parser.add_argument("value", help = "the value you are looking for")
        parser.add_argument("-second_search_field", help ="Second search field for crossed research")
        parser.add_argument("-second_value", help = "Second value for crossed research")
        parser.add_argument("-series", help="to show or download series")
        parser.add_argument("level", help="Enter query level : 'study' or 'series'")
        parser.add_argument("-instance_uid", help="Enter study instance uid or series instance uid")

        args = parser.parse_args()
        if args.action == "search" :
            criteria_kwargs = {args.search_field: args.value}
            if args.second_search_field and args.second_value:
                criteria_kwargs[args.second_search_field] = args.second_value
            criteria = SearchCriteria(**criteria_kwargs)
            results = controller.find(criteria)
            for idx, result in enumerate(results, 1):
                print(f"[{green(idx)}] {result}")
                print()

        elif args.action == "download":
            criteria_kwargs = {args.search_field: args.value}
            if args.second_search_field and args.second_value:
                criteria_kwargs[args.second_search_field] = args.second_value
            criteria = SearchCriteria(**criteria_kwargs)
            results = DownloadAction(criteria, args.instance_uid, args.level)
            results.execute()
            # results = results.execute()
            # for idx, result in enumerate(results, 1):
            #     print(f"[{green(idx)}] {result}")
            #     print()
            # select_download_data(args.instance_uid)


# for search, examples
    # python -m main date 20250923
    # python -m main patient_id MT1CX25072
# crossed search
    # python -m main search patient_name "rigler louis" -second_search_field date -second_value 20240101-20241231
    # python -m main study_uid 1.3.12.2.1107.5.2.43.67042.30000025072908312939600000007



if __name__ == "__main__":
    # test_find_logic()
    # test_find_connection()
    _start = time.time()
    main()
    tme = (time.time() - _start) / 60
    print(f"\n⏱️  Temps d'exécution: {tme:.2f} minutes")