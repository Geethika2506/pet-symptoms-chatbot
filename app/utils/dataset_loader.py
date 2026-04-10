"""
Dataset loader for pet health symptoms from Hugging Face.
Loads and caches the dataset locally for efficient access.
"""

import logging
from functools import lru_cache
from pathlib import Path

from datasets import load_dataset

logger = logging.getLogger(__name__)

# Cache directory for datasets
DATASETS_CACHE_DIR = Path.home() / ".cache" / "petcare-ai" / "datasets"
DATASET_NAME = "karenwky/pet-health-symptoms-dataset"


@lru_cache(maxsize=1)
def load_pet_health_symptoms_dataset():
    """
    Load the pet health symptoms dataset from Hugging Face.
    Results are cached in memory and on disk.
    
    Returns:
        dict: Dataset with 'train' split containing symptom data
    """
    try:
        logger.info(f"Loading dataset: {DATASET_NAME}")
        dataset = load_dataset(
            DATASET_NAME,
            cache_dir=str(DATASETS_CACHE_DIR),
            trust_remote_code=True,
        )
        logger.info(f"Successfully loaded dataset with {len(dataset['train'])} samples")
        return dataset
    except Exception as e:
        logger.error(f"Failed to load dataset: {e}")
        raise


def get_sample_by_condition(condition: str, limit: int = 5) -> list[dict]:
    """
    Get sample symptom descriptions for a specific condition.
    
    Args:
        condition: One of the 5 conditions:
                  'Skin Irritations', 'Digestive Issues', 'Parasites',
                  'Ear Infections', 'Mobility Problems'
        limit: Number of samples to return
    
    Returns:
        List of sample dictionaries with 'text' and 'record_type'
    """
    dataset = load_pet_health_symptoms_dataset()
    train_data = dataset["train"]
    
    # Filter by condition
    samples = [
        sample for sample in train_data
        if sample["condition"] == condition
    ][:limit]
    
    return samples


def get_all_conditions() -> list[str]:
    """Get list of all available health conditions in the dataset."""
    dataset = load_pet_health_symptoms_dataset()
    conditions = set(sample["condition"] for sample in dataset["train"])
    return sorted(list(conditions))


def get_record_types() -> list[str]:
    """Get list of all available record types in the dataset."""
    dataset = load_pet_health_symptoms_dataset()
    record_types = set(sample["record_type"] for sample in dataset["train"])
    return sorted(list(record_types))


def search_symptoms(query: str, limit: int = 10) -> list[dict]:
    """
    Search for symptoms matching a text query.
    
    Args:
        query: Search query (e.g., "scratching", "vomiting")
        limit: Maximum number of results to return
    
    Returns:
        List of matching samples
    """
    dataset = load_pet_health_symptoms_dataset()
    train_data = dataset["train"]
    query_lower = query.lower()
    
    results = [
        sample for sample in train_data
        if query_lower in sample["text"].lower()
    ][:limit]
    
    return results
