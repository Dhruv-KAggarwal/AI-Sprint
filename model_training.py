import os
import json
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer, AutoModel, AutoModelForSequenceClassification,
    TrainingArguments, Trainer, EarlyStoppingCallback
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, classification_report
import logging
from datetime import datetime
import pickle
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InsuranceContractDataset(Dataset):
    """Custom dataset for insurance contract clause classification"""
    
    def __init__(self, texts: List[str], labels: List[int], tokenizer, max_length: int = 512):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.labels[idx]
        
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }

class ModelTrainer:
    """Trainer for insurance contract analysis models"""
    
    def __init__(self, model_name: str = "distilbert-base-uncased", max_length: int = 512):
        self.model_name = model_name
        self.max_length = max_length
        self.tokenizer = None
        self.model = None
        self.label_encoder = None
        self.training_history = {}
        
        # Insurance-specific clause categories
        self.clause_categories = [
            "coverage_terms",
            "exclusions", 
            "claims_obligations",
            "premium_adjustments",
            "policy_limits",
            "deductibles",
            "renewal_terms",
            "cancellation_clauses",
            "force_majeure",
            "indemnification",
            "subrogation",
            "notice_requirements",
            "dispute_resolution",
            "governing_law",
            "regulatory_compliance"
        ]
        
        # Risk categories
        self.risk_categories = [
            "financial_exposure",
            "regulatory_risk",
            "operational_risk",
            "legal_risk",
            "reputational_risk"
        ]
    
    def prepare_training_data(self, documents: List[Dict[str, Any]]) -> Tuple[List[str], List[int], List[str], List[int]]:
        """Prepare training data from documents"""
        clause_texts = []
        clause_labels = []
        risk_texts = []
        risk_labels = []
        
        for doc in documents:
            # Extract clauses and their types
            clauses = doc.get("clauses", [])
            for clause in clauses:
                clause_texts.append(clause["text"])
                clause_type = clause.get("type", "unknown")
                if clause_type in self.clause_categories:
                    clause_labels.append(self.clause_categories.index(clause_type))
                else:
                    clause_labels.append(0)  # Default to first category
            
            # Extract risks and their types
            risks = doc.get("risks", [])
            for risk in risks:
                risk_texts.append(risk["description"])
                risk_type = risk.get("risk_type", "unknown")
                if risk_type in self.risk_categories:
                    risk_labels.append(self.risk_categories.index(risk_type))
                else:
                    risk_labels.append(0)  # Default to first category
        
        return clause_texts, clause_labels, risk_texts, risk_labels
    
    def create_synthetic_data(self, num_samples: int = 1000) -> Tuple[List[str], List[int], List[str], List[int]]:
        """Create synthetic training data for insurance contracts"""
        clause_texts = []
        clause_labels = []
        risk_texts = []
        risk_labels = []
        
        # Synthetic clause templates
        clause_templates = {
            "coverage_terms": [
                "This policy provides coverage for the following perils and risks as specified in the schedule",
                "Coverage is provided for the insured property against the risks listed in this policy",
                "The policy covers losses arising from the following covered perils",
                "This insurance policy provides protection against the following risks"
            ],
            "exclusions": [
                "The following are specifically excluded from coverage under this policy",
                "This policy does not cover losses arising from the following circumstances",
                "Coverage is not provided for the following exclusions listed below",
                "The following perils and risks are excluded from this policy"
            ],
            "claims_obligations": [
                "The insured must provide written notice of any claim within the specified time period",
                "All claims must be reported promptly and in accordance with the policy terms",
                "The insured is required to cooperate fully in the investigation of any claim",
                "Claims must be submitted with all required documentation and evidence"
            ],
            "premium_adjustments": [
                "Premium may be adjusted based on changes in risk exposure or claims history",
                "The insurer reserves the right to adjust premium rates at renewal",
                "Premium adjustments will be made in accordance with the rating factors",
                "Changes in premium will be communicated to the insured in writing"
            ],
            "policy_limits": [
                "The maximum amount payable under this policy is as specified in the schedule",
                "Policy limits apply to each occurrence and in the aggregate",
                "Coverage is subject to the limits of liability specified in this policy",
                "The total liability of the insurer shall not exceed the policy limits"
            ]
        }
        
        # Generate synthetic clause data
        for category, templates in clause_templates.items():
            for i in range(num_samples // len(clause_templates)):
                template = np.random.choice(templates)
                # Add some variation to the template
                variation = f" {np.random.choice(['Additionally,', 'Furthermore,', 'Moreover,', ''])}"
                synthetic_text = template + variation
                clause_texts.append(synthetic_text)
                clause_labels.append(self.clause_categories.index(category))
        
        # Synthetic risk templates
        risk_templates = {
            "financial_exposure": [
                "Potential unlimited liability exposure identified in this clause",
                "High financial exposure risk due to lack of policy limits",
                "Significant financial risk from blanket coverage provisions",
                "Unlimited liability creates substantial financial exposure"
            ],
            "regulatory_risk": [
                "Regulatory compliance risk identified in this provision",
                "Potential violation of insurance regulations in this clause",
                "Non-compliance with regulatory requirements poses significant risk",
                "Regulatory penalty risk due to unclear compliance provisions"
            ],
            "operational_risk": [
                "Operational risk from unclear procedures and requirements",
                "Insufficient notice periods create operational challenges",
                "Lack of clear documentation requirements poses operational risk",
                "Ambiguous terms create operational uncertainty and risk"
            ],
            "legal_risk": [
                "Legal risk from potentially unenforceable contract terms",
                "Conflicting provisions create legal uncertainty and risk",
                "Unclear governing law provisions pose legal risk",
                "Void or invalid terms create significant legal exposure"
            ],
            "reputational_risk": [
                "Reputational risk from public disclosure requirements",
                "Media attention risk due to transparency provisions",
                "Brand reputation risk from customer complaint procedures",
                "Public relations risk from regulatory action provisions"
            ]
        }
        
        # Generate synthetic risk data
        for category, templates in risk_templates.items():
            for i in range(num_samples // len(risk_templates)):
                template = np.random.choice(templates)
                synthetic_text = template
                risk_texts.append(synthetic_text)
                risk_labels.append(self.risk_categories.index(category))
        
        return clause_texts, clause_labels, risk_texts, risk_labels
    
    def train_clause_classifier(self, clause_texts: List[str], clause_labels: List[int], 
                              output_dir: str = "models/clause_classifier") -> Dict[str, Any]:
        """Train clause classification model"""
        logger.info("Training clause classification model...")
        
        # Initialize tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=len(self.clause_categories)
        )
        
        # Create label encoder
        self.label_encoder = {i: category for i, category in enumerate(self.clause_categories)}
        
        # Split data
        train_texts, val_texts, train_labels, val_labels = train_test_split(
            clause_texts, clause_labels, test_size=0.2, random_state=42, stratify=clause_labels
        )
        
        # Create datasets
        train_dataset = InsuranceContractDataset(train_texts, train_labels, self.tokenizer, self.max_length)
        val_dataset = InsuranceContractDataset(val_texts, val_labels, self.tokenizer, self.max_length)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=3,
            per_device_train_batch_size=16,
            per_device_eval_batch_size=16,
            warmup_steps=500,
            weight_decay=0.01,
            logging_dir=f"{output_dir}/logs",
            logging_steps=100,
            evaluation_strategy="steps",
            eval_steps=500,
            save_strategy="steps",
            save_steps=500,
            load_best_model_at_end=True,
            metric_for_best_model="eval_accuracy",
            greater_is_better=True,
            report_to=None  # Disable wandb
        )
        
        # Trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
        )
        
        # Train
        train_result = trainer.train()
        
        # Evaluate
        eval_result = trainer.evaluate()
        
        # Save model
        trainer.save_model()
        self.tokenizer.save_pretrained(output_dir)
        
        # Save label encoder
        with open(f"{output_dir}/label_encoder.pkl", "wb") as f:
            pickle.dump(self.label_encoder, f)
        
        # Training history
        self.training_history["clause_classifier"] = {
            "train_loss": train_result.training_loss,
            "eval_loss": eval_result["eval_loss"],
            "eval_accuracy": eval_result["eval_accuracy"],
            "training_time": train_result.metrics["train_runtime"]
        }
        
        logger.info(f"Clause classifier training completed. Accuracy: {eval_result['eval_accuracy']:.4f}")
        
        return {
            "model_path": output_dir,
            "accuracy": eval_result["eval_accuracy"],
            "loss": eval_result["eval_loss"],
            "training_time": train_result.metrics["train_runtime"]
        }
    
    def train_risk_classifier(self, risk_texts: List[str], risk_labels: List[int],
                            output_dir: str = "models/risk_classifier") -> Dict[str, Any]:
        """Train risk classification model"""
        logger.info("Training risk classification model...")
        
        # Initialize tokenizer and model
        tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=len(self.risk_categories)
        )
        
        # Create label encoder
        risk_label_encoder = {i: category for i, category in enumerate(self.risk_categories)}
        
        # Split data
        train_texts, val_texts, train_labels, val_labels = train_test_split(
            risk_texts, risk_labels, test_size=0.2, random_state=42, stratify=risk_labels
        )
        
        # Create datasets
        train_dataset = InsuranceContractDataset(train_texts, train_labels, tokenizer, self.max_length)
        val_dataset = InsuranceContractDataset(val_texts, val_labels, tokenizer, self.max_length)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=3,
            per_device_train_batch_size=16,
            per_device_eval_batch_size=16,
            warmup_steps=500,
            weight_decay=0.01,
            logging_dir=f"{output_dir}/logs",
            logging_steps=100,
            evaluation_strategy="steps",
            eval_steps=500,
            save_strategy="steps",
            save_steps=500,
            load_best_model_at_end=True,
            metric_for_best_model="eval_accuracy",
            greater_is_better=True,
            report_to=None
        )
        
        # Trainer
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
        )
        
        # Train
        train_result = trainer.train()
        
        # Evaluate
        eval_result = trainer.evaluate()
        
        # Save model
        trainer.save_model()
        tokenizer.save_pretrained(output_dir)
        
        # Save label encoder
        with open(f"{output_dir}/label_encoder.pkl", "wb") as f:
            pickle.dump(risk_label_encoder, f)
        
        # Training history
        self.training_history["risk_classifier"] = {
            "train_loss": train_result.training_loss,
            "eval_loss": eval_result["eval_loss"],
            "eval_accuracy": eval_result["eval_accuracy"],
            "training_time": train_result.metrics["train_runtime"]
        }
        
        logger.info(f"Risk classifier training completed. Accuracy: {eval_result['eval_accuracy']:.4f}")
        
        return {
            "model_path": output_dir,
            "accuracy": eval_result["eval_accuracy"],
            "loss": eval_result["eval_loss"],
            "training_time": train_result.metrics["train_runtime"]
        }
    
    def train_models(self, documents: List[Dict[str, Any]] = None, 
                    use_synthetic_data: bool = True) -> Dict[str, Any]:
        """Train both clause and risk classification models"""
        logger.info("Starting model training pipeline...")
        
        results = {}
        
        # Prepare or generate training data
        if documents and len(documents) > 0:
            clause_texts, clause_labels, risk_texts, risk_labels = self.prepare_training_data(documents)
        elif use_synthetic_data:
            clause_texts, clause_labels, risk_texts, risk_labels = self.create_synthetic_data()
        else:
            raise ValueError("No training data provided and synthetic data generation disabled")
        
        # Create output directories
        os.makedirs("models/clause_classifier", exist_ok=True)
        os.makedirs("models/risk_classifier", exist_ok=True)
        
        # Train clause classifier
        if len(clause_texts) > 0:
            clause_result = self.train_clause_classifier(clause_texts, clause_labels)
            results["clause_classifier"] = clause_result
        else:
            logger.warning("No clause data available for training")
        
        # Train risk classifier
        if len(risk_texts) > 0:
            risk_result = self.train_risk_classifier(risk_texts, risk_labels)
            results["risk_classifier"] = risk_result
        else:
            logger.warning("No risk data available for training")
        
        # Save training summary
        training_summary = {
            "training_date": datetime.now().isoformat(),
            "model_name": self.model_name,
            "max_length": self.max_length,
            "clause_categories": self.clause_categories,
            "risk_categories": self.risk_categories,
            "training_data_size": {
                "clause_samples": len(clause_texts),
                "risk_samples": len(risk_texts)
            },
            "results": results,
            "training_history": self.training_history
        }
        
        with open("models/training_summary.json", "w") as f:
            json.dump(training_summary, f, indent=2)
        
        logger.info("Model training pipeline completed successfully")
        
        return training_summary

class ModelInference:
    """Inference class for trained models"""
    
    def __init__(self, clause_model_path: str = "models/clause_classifier",
                 risk_model_path: str = "models/risk_classifier"):
        self.clause_model_path = clause_model_path
        self.risk_model_path = risk_model_path
        self.clause_tokenizer = None
        self.clause_model = None
        self.risk_tokenizer = None
        self.risk_model = None
        self.clause_label_encoder = None
        self.risk_label_encoder = None
        
        self.load_models()
    
    def load_models(self):
        """Load trained models and tokenizers"""
        try:
            # Load clause classifier
            if os.path.exists(self.clause_model_path):
                self.clause_tokenizer = AutoTokenizer.from_pretrained(self.clause_model_path)
                self.clause_model = AutoModelForSequenceClassification.from_pretrained(self.clause_model_path)
                
                with open(f"{self.clause_model_path}/label_encoder.pkl", "rb") as f:
                    self.clause_label_encoder = pickle.load(f)
                
                logger.info("Clause classifier loaded successfully")
            
            # Load risk classifier
            if os.path.exists(self.risk_model_path):
                self.risk_tokenizer = AutoTokenizer.from_pretrained(self.risk_model_path)
                self.risk_model = AutoModelForSequenceClassification.from_pretrained(self.risk_model_path)
                
                with open(f"{self.risk_model_path}/label_encoder.pkl", "rb") as f:
                    self.risk_label_encoder = pickle.load(f)
                
                logger.info("Risk classifier loaded successfully")
                
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
    
    def predict_clause_type(self, text: str) -> Dict[str, Any]:
        """Predict clause type for given text"""
        if not self.clause_model or not self.clause_tokenizer:
            return {"error": "Clause classifier not loaded"}
        
        # Tokenize input
        inputs = self.clause_tokenizer(
            text,
            truncation=True,
            padding=True,
            max_length=512,
            return_tensors="pt"
        )
        
        # Predict
        with torch.no_grad():
            outputs = self.clause_model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            predicted_class = torch.argmax(predictions, dim=-1).item()
            confidence = predictions[0][predicted_class].item()
        
        # Get label
        predicted_label = self.clause_label_encoder.get(predicted_class, "unknown")
        
        return {
            "predicted_type": predicted_label,
            "confidence": confidence,
            "all_predictions": {
                self.clause_label_encoder.get(i, f"class_{i}"): predictions[0][i].item()
                for i in range(len(self.clause_label_encoder))
            }
        }
    
    def predict_risk_type(self, text: str) -> Dict[str, Any]:
        """Predict risk type for given text"""
        if not self.risk_model or not self.risk_tokenizer:
            return {"error": "Risk classifier not loaded"}
        
        # Tokenize input
        inputs = self.risk_tokenizer(
            text,
            truncation=True,
            padding=True,
            max_length=512,
            return_tensors="pt"
        )
        
        # Predict
        with torch.no_grad():
            outputs = self.risk_model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            predicted_class = torch.argmax(predictions, dim=-1).item()
            confidence = predictions[0][predicted_class].item()
        
        # Get label
        predicted_label = self.risk_label_encoder.get(predicted_class, "unknown")
        
        return {
            "predicted_type": predicted_label,
            "confidence": confidence,
            "all_predictions": {
                self.risk_label_encoder.get(i, f"class_{i}"): predictions[0][i].item()
                for i in range(len(self.risk_label_encoder))
            }
        }

def main():
    """Main function for training models"""
    # Initialize trainer
    trainer = ModelTrainer()
    
    # Train models with synthetic data
    results = trainer.train_models(use_synthetic_data=True)
    
    print("Training completed successfully!")
    print(f"Results: {json.dumps(results, indent=2)}")

if __name__ == "__main__":
    main()
