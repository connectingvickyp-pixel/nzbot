import pandas as pd
import os
from src import config

class ExcelWriter:
    """Handles Excel file operations and resume support."""

    def __init__(self, file_path=config.OUTPUT_EXCEL):
        self.file_path = file_path
        self.columns = config.COLUMNS
        self.df = self._load_existing()

    def _load_existing(self):
        """Loads existing Excel file if it exists, otherwise creates new DataFrame."""
        if os.path.exists(self.file_path):
            try:
                return pd.read_excel(self.file_path)
            except Exception as e:
                print(f"Error loading existing Excel: {e}")
                return pd.DataFrame(columns=self.columns)
        return pd.DataFrame(columns=self.columns)

    def get_processed_companies(self):
        """Returns a list of company names already in the Excel file."""
        if self.df.empty:
            return []
        return self.df["Company Name"].tolist()

    def add_record(self, record):
        """Adds or updates a record in the DataFrame."""
        company = record.get("Company Name")

        # Create a DataFrame for the new record
        new_row_df = pd.DataFrame([record])

        if company in self.df["Company Name"].values:
            # Update existing row
            for col in self.columns:
                if col in record:
                    self.df.loc[self.df["Company Name"] == company, col] = record[col]
        else:
            # Append new row
            self.df = pd.concat([self.df, new_row_df], ignore_index=True)

    def save(self):
        """Saves the DataFrame to the Excel file."""
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        self.df.to_excel(self.file_path, index=False)
