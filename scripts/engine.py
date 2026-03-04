from abc import ABC, abstractmethod
from pathlib import Path
from storage import StorageManager
from database import VersionManager
from logger import get_logger
from extractor import extract
from merge_engine import merge
from diff import diff
from agent import generate

logger = get_logger()

class PipelineStrategy(ABC):
    @abstractmethod
    def process(self, transcript: str, account_id: str, company_name: str, current_version: int, storage: StorageManager) -> tuple[int|None, dict|None, dict|None]:
        """
        Processes a transcript and returns (new_version, final_memo, agent_spec)
        Returns (None, None, None) if processing should be skipped.
        """
        pass

class DemoStrategy(PipelineStrategy):
    def process(self, transcript: str, account_id: str, company_name: str, current_version: int, storage: StorageManager):
        extracted = extract(transcript)
        new_version = 1
        agent_spec = generate(extracted, new_version)
        return new_version, extracted, agent_spec

class UpdateStrategy(PipelineStrategy):
    def process(self, transcript: str, account_id: str, company_name: str, current_version: int, storage: StorageManager):
        if current_version == 0:
            logger.warning(f"No existing version found for {account_id}, skipping update.")
            return None, None, None
            
        old_data = storage.read_json(account_id, current_version, "memo.json")
        if not old_data:
            logger.warning(f"Old memo not found for {account_id}, skipping.")
            return None, None, None

        extracted = extract(transcript)
        final_memo = merge(old_data, extracted)
        new_version = current_version + 1
        
        changes = diff(old_data, final_memo)
        storage.write_account_root_json(account_id, f"changes_v{new_version}.json", changes)

        agent_spec = generate(final_memo, new_version)
        return new_version, final_memo, agent_spec


class PipelineEngine:
    def __init__(self, base_dir: Path):
        self.storage = StorageManager(base_dir)
        self.version_manager = VersionManager(base_dir)
        self.logger = logger

    def run(self, input_folder: Path, strategy: PipelineStrategy):
        if not input_folder.exists():
            self.logger.error(f"Input folder not found: {input_folder}")
            return

        processed_count = 0
        skipped_count = 0
        error_count = 0

        for file_path in input_folder.iterdir():
            if not file_path.is_file():
                continue
                
            try:
                self.logger.info(f"Processing file: {file_path.name}")
                transcript = self.storage.read_text(file_path)
                
                # Preliminary extraction to determine account
                initial_extract = extract(transcript)
                account_id = initial_extract.get("account_id")
                company_name = initial_extract.get("company_name")
                
                if not account_id:
                    self.logger.warning(f"Skipping {file_path.name}: No account_id extracted.")
                    skipped_count += 1
                    continue
                    
                current_version = self.version_manager.get_version(account_id)
                new_version, final_memo, agent_spec = strategy.process(transcript, account_id, company_name, current_version, self.storage)
                
                if new_version is not None:
                    self.storage.write_json(account_id, new_version, "memo.json", final_memo)
                    self.storage.write_json(account_id, new_version, "agent_spec.json", agent_spec)
                    self.version_manager.update_version(account_id, company_name, new_version)
                    self.logger.info(f"Successfully processed {account_id} -> v{new_version}")
                    processed_count += 1
                else:
                    self.logger.info(f"Skipped processing for {account_id}")
                    skipped_count += 1

            except Exception as e:
                self.logger.error(f"Error processing {file_path.name}: {str(e)}")
                error_count += 1
                
        self.logger.info(f"Pipeline run complete. Processed: {processed_count}, Skipped: {skipped_count}, Errors: {error_count}")
