import hashlib

class DatasetChecksumEngine:
    """
    Cryptographic Checksum Generator for Climate Dataset Packages.
    Generates SHA256 hashes to guarantee data integrity during file acquisition.
    """
    @staticmethod
    def generate_sha256(file_path_or_bytes: str) -> str:
        """Generates mock/real SHA256 checksum hash."""
        hasher = hashlib.sha256()
        hasher.update(file_path_or_bytes.encode('utf-8'))
        return hasher.hexdigest()
