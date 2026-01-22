#!/usr/bin/env python3
"""
Script to find orders that contain items without "Pre-Order" in the line item name.

This script reads a Shopify export CSV file and identifies:
- Column A "Name": Order numbers (e.g., #22068)
- Column R "Lineitem name": Product names

It outputs a list of order numbers that have at least one line item
that does NOT start with "Pre-Order" (case-insensitive).
"""

import csv
import re
from collections import defaultdict


def is_preorder_item(lineitem_name: str) -> bool:
    """
    Check if a line item name starts with any variation of "Pre-Order".
    
    Handles variations like:
    - Pre-Order
    - PreOrder
    - Pre Order
    - Preorder
    - pre-order (case insensitive)
    
    Args:
        lineitem_name: The line item name to check
        
    Returns:
        True if the item starts with a pre-order variation, False otherwise
    """
    if not lineitem_name:
        return False
    
    # Pattern matches: pre-order, preorder, pre order (case insensitive)
    # Must be at the start of the string
    pattern = r'^pre[-\s]?order'
    return bool(re.match(pattern, lineitem_name.strip(), re.IGNORECASE))


def find_orders_with_non_preorder_items(csv_file_path: str) -> dict:
    """
    Find all orders that contain at least one non-pre-order item.
    
    Args:
        csv_file_path: Path to the Shopify orders export CSV
        
    Returns:
        Dictionary with order numbers as keys and lists of non-pre-order items as values
    """
    orders_with_non_preorder = defaultdict(list)
    
    with open(csv_file_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            order_number = row.get('Name', '').strip()
            lineitem_name = row.get('Lineitem name', '').strip()
            
            # Skip empty rows
            if not order_number or not lineitem_name:
                continue
            
            # Check if this item does NOT have "Pre-Order" in front
            if not is_preorder_item(lineitem_name):
                orders_with_non_preorder[order_number].append(lineitem_name)
    
    return dict(orders_with_non_preorder)


def main():
    import sys
    
    # Default CSV file path
    csv_file = 'orders_export.csv'
    
    # Allow custom file path as command line argument
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    
    print(f"Reading orders from: {csv_file}")
    print("-" * 60)
    
    try:
        results = find_orders_with_non_preorder_items(csv_file)
        
        if not results:
            print("\n✓ All orders contain only pre-order items!")
            print("No orders found with non-pre-order items.")
        else:
            print(f"\n⚠ Found {len(results)} order(s) with non-pre-order items:\n")
            
            for order_number, items in sorted(results.items()):
                print(f"Order: {order_number}")
                for item in items:
                    print(f"  - {item}")
                print()
            
            # Also output just the order numbers for easy copying
            print("-" * 60)
            print("ORDER NUMBERS ONLY:")
            print("-" * 60)
            for order_number in sorted(results.keys()):
                print(order_number)
            
            # Save results to a file
            output_file = 'non_preorder_orders.txt'
            with open(output_file, 'w') as f:
                f.write("Orders with Non-Pre-Order Items\n")
                f.write("=" * 40 + "\n\n")
                
                for order_number, items in sorted(results.items()):
                    f.write(f"Order: {order_number}\n")
                    for item in items:
                        f.write(f"  - {item}\n")
                    f.write("\n")
                
                f.write("-" * 40 + "\n")
                f.write("ORDER NUMBERS ONLY:\n")
                f.write("-" * 40 + "\n")
                for order_number in sorted(results.keys()):
                    f.write(f"{order_number}\n")
            
            print(f"\nResults also saved to: {output_file}")
            
    except FileNotFoundError:
        print(f"Error: Could not find file '{csv_file}'")
        print("Please make sure the file exists or provide the correct path.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
