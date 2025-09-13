#!/usr/bin/env python3
"""
Debug script to see what's in the processed data
"""

import json
import os
from pathlib import Path

def debug_processed_data():
    """Debug the processed data to see what was extracted"""
    data_file = Path("processed_data") / "contract_data.json"
    
    if not data_file.exists():
        print("❌ No processed data file found")
        return
    
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print("📊 Processed Data Analysis:")
        print("=" * 50)
        
        # Document info
        doc_info = data.get("document_info", {})
        print(f"📄 Document: {doc_info.get('file_name', 'Unknown')}")
        print(f"📄 Word Count: {doc_info.get('word_count', 0):,}")
        print(f"📄 Pages: {doc_info.get('total_pages', 'Unknown')}")
        
        # Clauses
        clauses = data.get("clauses", [])
        print(f"\n📝 Clauses Found: {len(clauses)}")
        
        if clauses:
            print("\nClause Categories:")
            categories = {}
            for clause in clauses:
                cat = clause.get("category", "unknown")
                categories[cat] = categories.get(cat, 0) + 1
            
            for cat, count in sorted(categories.items()):
                print(f"  • {cat}: {count} clauses")
            
            print("\nSample Clauses:")
            for i, clause in enumerate(clauses[:5], 1):
                print(f"  {i}. [{clause.get('category', 'unknown')}] {clause.get('text', '')[:100]}...")
        
        # Risks
        risks = data.get("risks", [])
        print(f"\n⚠️ Risks Found: {len(risks)}")
        
        if risks:
            print("\nRisk Types:")
            risk_types = {}
            for risk in risks:
                risk_type = risk.get("type", "unknown")
                risk_types[risk_type] = risk_types.get(risk_type, 0) + 1
            
            for risk_type, count in sorted(risk_types.items()):
                print(f"  • {risk_type}: {count} risks")
            
            print("\nSample Risks:")
            for i, risk in enumerate(risks[:5], 1):
                print(f"  {i}. [{risk.get('severity', 'unknown')}] {risk.get('description', '')[:100]}...")
        
        # Key terms
        key_terms = data.get("key_terms", {})
        print(f"\n🔑 Key Terms:")
        for term_type, terms in key_terms.items():
            if terms:
                print(f"  • {term_type}: {len(terms)} items")
                if len(terms) > 0:
                    print(f"    Sample: {terms[:3]}")
        
        # Raw text sample
        raw_text = data.get("raw_text", "")
        if raw_text:
            print(f"\n📄 Raw Text Sample (first 500 chars):")
            print(f"  {raw_text[:500]}...")
            
            # Look for specific terms
            print(f"\n🔍 Searching for specific terms in raw text:")
            search_terms = ["coverage", "limit", "maximum", "premium", "deductible", "claim", "exclusion"]
            for term in search_terms:
                count = raw_text.lower().count(term.lower())
                if count > 0:
                    print(f"  • '{term}': {count} occurrences")
                else:
                    print(f"  • '{term}': 0 occurrences")
        
    except Exception as e:
        print(f"❌ Error reading processed data: {e}")

if __name__ == "__main__":
    debug_processed_data()
