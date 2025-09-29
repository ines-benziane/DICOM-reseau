from .engine import add_mapping, read_mappings, DEFAULT_CSV_PATH

class DicomPseudonymizer:
    def __init__(self, csv_path=DEFAULT_CSV_PATH):
        self.csv_path = csv_path 
    
    def pseudonymize_file(self, ds):
        return add_mapping(ds, self.csv_path)