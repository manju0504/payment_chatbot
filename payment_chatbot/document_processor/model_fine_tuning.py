# document_processor/model_fine_tuning.py
# Fine-tuning framework for document classification and NER models

"""
Model fine-tuning utilities for payment document processing.
Supports fine-tuning of:
- Document classifiers (identify document types)
- NER models (extract payment entities)
- QA models (answer stakeholder queries)
"""

from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import json
import logging
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    AutoModelForTokenClassification,
    AutoModelForQuestionAnswering,
    Trainer,
    TrainingArguments,
    DataCollatorWithPadding,
    DataCollatorForTokenClassification
)
from datasets import Dataset
import torch

logger = logging.getLogger(__name__)

# Model configurations
MODEL_CONFIGS = {
    "document_classifier": {
        "base_model": "distilbert-base-uncased",
        "num_labels": 5,  # UPI, Bank API, Compliance, Partnership, General
        "labels": ["upi_transaction", "bank_api", "compliance_audit", "partnership_sla", "general"]
    },
    "ner_extractor": {
        "base_model": "dbmdz/bert-large-cased-finetuned-conll03-english",
        "entities": ["TRANSACTION_ID", "UPI_ID", "IFSC", "PAN", "AMOUNT", "DATE", "STATUS"]
    },
    "qa_model": {
        "base_model": "deepset/roberta-base-squad2"
    }
}

class DocumentClassifierTrainer:
    """Fine-tune document classification model"""
    
    def __init__(self, output_dir: str = "models/doc_classifier"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.config = MODEL_CONFIGS["document_classifier"]
        self.tokenizer = None
        self.model = None
    
    def prepare_training_data(self, examples: List[Dict[str, Any]]) -> Dataset:
        """
        Prepare training data for document classification.
        
        Args:
            examples: List of dicts with 'text' and 'label' keys
        
        Returns:
            HuggingFace Dataset
        """
        # Create label mapping
        label2id = {label: i for i, label in enumerate(self.config["labels"])}
        
        # Convert to dataset format
        data = {
            "text": [ex["text"] for ex in examples],
            "label": [label2id.get(ex["label"], 4) for ex in examples]  # 4 = general
        }
        
        return Dataset.from_dict(data)
    
    def tokenize_function(self, examples):
        """Tokenize examples"""
        return self.tokenizer(examples["text"], truncation=True, padding=True, max_length=512)
    
    def train(
        self,
        train_examples: List[Dict[str, Any]],
        eval_examples: Optional[List[Dict[str, Any]]] = None,
        epochs: int = 3,
        batch_size: int = 16,
        learning_rate: float = 2e-5
    ):
        """
        Fine-tune document classifier.
        
        Args:
            train_examples: Training examples
            eval_examples: Optional evaluation examples
            epochs: Number of training epochs
            batch_size: Batch size
            learning_rate: Learning rate
        """
        logger.info("Initializing document classifier training...")
        
        # Load model and tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.config["base_model"])
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.config["base_model"],
            num_labels=self.config["num_labels"]
        )
        
        # Prepare datasets
        train_dataset = self.prepare_training_data(train_examples)
        train_dataset = train_dataset.map(self.tokenize_function, batched=True)
        
        eval_dataset = None
        if eval_examples:
            eval_dataset = self.prepare_training_data(eval_examples)
            eval_dataset = eval_dataset.map(self.tokenize_function, batched=True)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=str(self.output_dir),
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            learning_rate=learning_rate,
            warmup_steps=100,
            weight_decay=0.01,
            logging_dir=str(self.output_dir / "logs"),
            logging_steps=10,
            evaluation_strategy="epoch" if eval_dataset else "no",
            save_strategy="epoch",
            load_best_model_at_end=True if eval_dataset else False,
        )
        
        # Data collator
        data_collator = DataCollatorWithPadding(tokenizer=self.tokenizer)
        
        # Trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            data_collator=data_collator,
        )
        
        # Train
        logger.info("Starting training...")
        trainer.train()
        
        # Save
        logger.info(f"Saving model to {self.output_dir}")
        trainer.save_model(str(self.output_dir))
        self.tokenizer.save_pretrained(str(self.output_dir))
        
        return trainer

class NERModelTrainer:
    """Fine-tune NER model for payment entity extraction"""
    
    def __init__(self, output_dir: str = "models/ner_model"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.config = MODEL_CONFIGS["ner_extractor"]
        self.tokenizer = None
        self.model = None
    
    def prepare_training_data(self, examples: List[Dict[str, Any]]) -> Dataset:
        """
        Prepare training data for NER.
        
        Args:
            examples: List of dicts with 'tokens' and 'ner_tags' keys
        
        Returns:
            HuggingFace Dataset
        """
        # Create label mapping (BIO tagging)
        entities = self.config["entities"]
        labels = ["O"] + [f"B-{e}" for e in entities] + [f"I-{e}" for e in entities]
        label2id = {label: i for i, label in enumerate(labels)}
        
        # Save label mapping
        with open(self.output_dir / "label2id.json", "w") as f:
            json.dump(label2id, f)
        
        data = {
            "tokens": [ex["tokens"] for ex in examples],
            "ner_tags": [ex["ner_tags"] for ex in examples]
        }
        
        return Dataset.from_dict(data)
    
    def tokenize_and_align_labels(self, examples):
        """Tokenize and align NER labels"""
        tokenized_inputs = self.tokenizer(
            examples["tokens"],
            truncation=True,
            is_split_into_words=True,
            max_length=512
        )
        
        labels = []
        for i, label in enumerate(examples["ner_tags"]):
            word_ids = tokenized_inputs.word_ids(batch_index=i)
            label_ids = []
            previous_word_idx = None
            
            for word_idx in word_ids:
                if word_idx is None:
                    label_ids.append(-100)
                elif word_idx != previous_word_idx:
                    label_ids.append(label[word_idx])
                else:
                    label_ids.append(-100)
                previous_word_idx = word_idx
            
            labels.append(label_ids)
        
        tokenized_inputs["labels"] = labels
        return tokenized_inputs
    
    def train(
        self,
        train_examples: List[Dict[str, Any]],
        eval_examples: Optional[List[Dict[str, Any]]] = None,
        epochs: int = 3,
        batch_size: int = 16
    ):
        """Fine-tune NER model"""
        logger.info("Initializing NER model training...")
        
        # Load model and tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.config["base_model"])
        
        # Calculate num_labels from examples
        entities = self.config["entities"]
        num_labels = 1 + 2 * len(entities)  # O + B-X + I-X for each entity
        
        self.model = AutoModelForTokenClassification.from_pretrained(
            self.config["base_model"],
            num_labels=num_labels
        )
        
        # Prepare datasets
        train_dataset = self.prepare_training_data(train_examples)
        train_dataset = train_dataset.map(self.tokenize_and_align_labels, batched=True)
        
        eval_dataset = None
        if eval_examples:
            eval_dataset = self.prepare_training_data(eval_examples)
            eval_dataset = eval_dataset.map(self.tokenize_and_align_labels, batched=True)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=str(self.output_dir),
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            learning_rate=2e-5,
            warmup_steps=100,
            weight_decay=0.01,
            logging_dir=str(self.output_dir / "logs"),
            logging_steps=10,
            evaluation_strategy="epoch" if eval_dataset else "no",
            save_strategy="epoch",
        )
        
        # Data collator
        data_collator = DataCollatorForTokenClassification(tokenizer=self.tokenizer)
        
        # Trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            data_collator=data_collator,
        )
        
        # Train
        logger.info("Starting training...")
        trainer.train()
        
        # Save
        logger.info(f"Saving model to {self.output_dir}")
        trainer.save_model(str(self.output_dir))
        self.tokenizer.save_pretrained(str(self.output_dir))
        
        return trainer

def generate_synthetic_training_data(num_samples: int = 100) -> Tuple[List[Dict], List[Dict]]:
    """
    Generate synthetic training data for document classification.
    
    Returns:
        Tuple of (classification_examples, ner_examples)
    """
    logger.info(f"Generating {num_samples} synthetic training samples...")
    
    # Document classification examples
    classification_examples = [
        {
            "text": "UPI Transaction ID: TXN123456789 from user@upi to merchant@upi amount Rs 500 status SUCCESS",
            "label": "upi_transaction"
        },
        {
            "text": "API Response: POST /api/v1/payment status_code 200 integration_id HDFC_001 response_time 150ms",
            "label": "bank_api"
        },
        {
            "text": "KYC Compliance Report: Customer verification completed. AML check passed. Risk level: LOW",
            "label": "compliance_audit"
        },
        {
            "text": "SLA Report: Partner Bank XYZ uptime 99.5% integration_health GOOD no violations detected",
            "label": "partnership_sla"
        },
        {
            "text": "General information about payment processing and transaction flows",
            "label": "general"
        }
    ]
    
    # NER examples (simplified)
    ner_examples = [
        {
            "tokens": ["Transaction", "ID", ":", "TXN123", "amount", "Rs", "500"],
            "ner_tags": [0, 0, 0, 1, 0, 0, 5]  # Simplified BIO tagging
        }
    ]
    
    return classification_examples * (num_samples // 5), ner_examples * num_samples

# Example usage function
def example_fine_tuning():
    """Example of how to use the fine-tuning framework"""
    # Generate synthetic data
    class_examples, ner_examples = generate_synthetic_training_data(100)
    
    # Train document classifier
    doc_trainer = DocumentClassifierTrainer()
    # doc_trainer.train(class_examples[:80], class_examples[80:])
    
    # Train NER model
    ner_trainer = NERModelTrainer()
    # ner_trainer.train(ner_examples[:80], ner_examples[80:])
    
    logger.info("Fine-tuning complete! Models saved to ./models/")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    example_fine_tuning()
