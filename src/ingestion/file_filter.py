"""Classify direct documents, preprocessable xlsx workbooks and exclusions."""

SUPPORTED_EXTENSIONS = { #what documents are currently accepted for ingestion and processing by VDR app 
    ".pdf",
    ".docx",
    ".pptx",
    ".txt",
    ".md",
}

IGNORED_FILENAMES = {
    ".ds_store",
    "thumbs.db",
}

IGNORED_PREFIXES = (
    "~$",
)


def classify_file(file_record: dict) -> dict:
    """Classify a scanned file record.

    Args:
        file_record:
            File metadata returned by scan_vdr_folder.

    Returns:
        A copy of the file record with classification fields added.
    """

    classified = file_record.copy()

    filename = classified["filename"].lower()
    extension = classified["extension"].lower()
    size_bytes = classified["size_bytes"]

    if filename in IGNORED_FILENAMES: #If filename is in the list of ignored filenames classify as ignored and return reasoning 
        classified["classification_status"] = "ignored"
        classified["classification_reason"] = "Ignored system file"
        return classified

    if filename.startswith(IGNORED_PREFIXES): #If filename starts with any of the ignored prefixes classify as ignored and return reasoning 
        classified["classification_status"] = "ignored"
        classified["classification_reason"] = "Ignored temporary Office file"
        return classified

    if size_bytes == 0: #If file size is 0 bytes classify as ignored and return reasoning (empty file)
        classified["classification_status"] = "ignored"
        classified["classification_reason"] = "Empty file"
        return classified

    if extension == ".xlsx": #Separate handling for excel files - not directly uploaded but require processing to extract worksheets and convert to markdown 
        classified["classification_status"] = "preprocess"
        classified["classification_reason"] = "Excel worksheet preprocessing required" #Happens in excel_processing.py and excel_parser.py (it extracts worksheets and converts them to markdown)
        return classified

    if extension not in SUPPORTED_EXTENSIONS: #If file extension is not in the list of supported extensions classify as unsupported and return reasoning
        classified["classification_status"] = "unsupported"
        classified["classification_reason"] = (
            f"Unsupported file extension: {extension}"
        )
        return classified

    classified["classification_status"] = "supported" #If file passes all classification checks classify as supported
    classified["classification_reason"] = "Supported file type"
    return classified


def classify_files(file_records: list[dict]) -> list[dict]: #function to classify multiple files at once - file_records as parameter and returns list of classified files as dictionaries (key value pairs)
    """Classify multiple scanned file records."""

    return [classify_file(file_record) for file_record in file_records] #return via for loop - iterate through each "data point" in file_records and classify using classify_file function above 
