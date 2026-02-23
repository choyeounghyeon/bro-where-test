#!/usr/bin/env python3
"""
PR Body Checker Script
Validates PR descriptions against quality gate requirements.
"""

import sys
import re
import argparse
from typing import Dict, List, Tuple


class PRBodyChecker:
    """Validates PR body content against quality gates."""
    
    def __init__(self, min_plan_length: int = 100, min_context_length: int = 100, 
                 min_checklist_items: int = 3, min_manual_refs: int = 2):
        self.min_plan_length = min_plan_length
        self.min_context_length = min_context_length
        self.min_checklist_items = min_checklist_items
        self.min_manual_refs = min_manual_refs
        self.errors: List[str] = []
        self.warnings: List[str] = []
        
    def extract_section(self, body: str, section_name: str) -> str:
        """Extract content of a specific section from PR body."""
        # Match section headers with optional anchor links
        pattern = rf'##\s+{section_name}.*?\n(.*?)(?=\n##\s+|\Z)'
        match = re.search(pattern, body, re.DOTALL | re.IGNORECASE)
        if not match:
            return ""
        
        content = match.group(1).strip()
        # Remove HTML comments
        content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)
        return content.strip()
    
    def count_checklist_items(self, content: str) -> int:
        """Count markdown checklist items in content."""
        # Match both checked and unchecked items
        pattern = r'^\s*-\s+\[([ xX])\]\s+.+$'
        matches = re.findall(pattern, content, re.MULTILINE)
        return len(matches)
    
    def count_manual_references(self, content: str) -> int:
        """Count manual chapter references in content."""
        # Match markdown links to manual chapters
        pattern = r'\[.+?\]\(docs/manual/chapters/.+?\.md\)'
        matches = re.findall(pattern, content)
        return len(matches)
    
    def check_content_length(self, content: str, min_length: int, section_name: str) -> bool:
        """Check if content meets minimum length requirement."""
        # Remove markdown formatting and extra whitespace for accurate count
        clean_content = re.sub(r'[#*_`\[\]\(\)]', '', content)
        clean_content = ' '.join(clean_content.split())
        
        length = len(clean_content)
        if length < min_length:
            self.errors.append(
                f"{section_name} section is too short: {length} characters "
                f"(minimum: {min_length})"
            )
            return False
        return True
    
    def validate(self, pr_body: str) -> Tuple[bool, List[str], List[str]]:
        """
        Validate PR body against all quality gates.
        
        Returns:
            Tuple of (is_valid, errors, warnings)
        """
        self.errors = []
        self.warnings = []
        
        # Check for required sections
        required_sections = ['Plan', 'Context', 'Checklist', 'Manuals Referenced', 'Verification']
        for section in required_sections:
            content = self.extract_section(pr_body, section)
            if not content:
                self.errors.append(f"Missing required section: {section}")
        
        # Validate Plan section
        plan_content = self.extract_section(pr_body, 'Plan')
        if plan_content:
            self.check_content_length(plan_content, self.min_plan_length, 'Plan')
        
        # Validate Context section
        context_content = self.extract_section(pr_body, 'Context')
        if context_content:
            self.check_content_length(context_content, self.min_context_length, 'Context')
        
        # Validate Checklist
        checklist_content = self.extract_section(pr_body, 'Checklist')
        if checklist_content:
            item_count = self.count_checklist_items(checklist_content)
            if item_count < self.min_checklist_items:
                self.errors.append(
                    f"Checklist has {item_count} items, minimum required: {self.min_checklist_items}"
                )
        
        # Validate Manual References
        manuals_content = self.extract_section(pr_body, 'Manuals Referenced')
        if manuals_content:
            ref_count = self.count_manual_references(manuals_content)
            if ref_count < self.min_manual_refs:
                self.errors.append(
                    f"Only {ref_count} manual chapters referenced, minimum required: {self.min_manual_refs}"
                )
        
        # Check Verification section has some content
        verification_content = self.extract_section(pr_body, 'Verification')
        if verification_content and len(verification_content) < 50:
            self.warnings.append(
                "Verification section seems minimal. Consider adding more proof of testing."
            )
        
        is_valid = len(self.errors) == 0
        return is_valid, self.errors, self.warnings


def main():
    parser = argparse.ArgumentParser(
        description='Validate PR body against quality gate requirements'
    )
    parser.add_argument(
        'pr_body_file',
        help='Path to file containing PR body content'
    )
    parser.add_argument(
        '--min-plan-length',
        type=int,
        default=100,
        help='Minimum character length for Plan section (default: 100)'
    )
    parser.add_argument(
        '--min-context-length',
        type=int,
        default=100,
        help='Minimum character length for Context section (default: 100)'
    )
    parser.add_argument(
        '--min-checklist-items',
        type=int,
        default=3,
        help='Minimum number of checklist items (default: 3)'
    )
    parser.add_argument(
        '--min-manual-refs',
        type=int,
        default=2,
        help='Minimum number of manual references (default: 2)'
    )
    
    args = parser.parse_args()
    
    try:
        with open(args.pr_body_file, 'r', encoding='utf-8') as f:
            pr_body = f.read()
    except FileNotFoundError:
        print(f"Error: File not found: {args.pr_body_file}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)
    
    checker = PRBodyChecker(
        min_plan_length=args.min_plan_length,
        min_context_length=args.min_context_length,
        min_checklist_items=args.min_checklist_items,
        min_manual_refs=args.min_manual_refs
    )
    
    is_valid, errors, warnings = checker.validate(pr_body)
    
    # Print results
    if errors:
        print("❌ PR Quality Gate Failed\n", file=sys.stderr)
        print("Errors:", file=sys.stderr)
        for error in errors:
            print(f"  • {error}", file=sys.stderr)
        print()
    
    if warnings:
        print("⚠️  Warnings:", file=sys.stderr)
        for warning in warnings:
            print(f"  • {warning}", file=sys.stderr)
        print()
    
    if is_valid:
        print("✅ PR Quality Gate Passed")
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
