#!/usr/bin/env python3
"""
Dolibarr REST API Client
Handles searching for customers by phone number
"""

import requests
import logging
import re
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class DolibarrClient:
    """Client for interacting with Dolibarr REST API"""
    
    def __init__(self, base_url: str, api_key: str, timeout: int = 5):
        """
        Initialize Dolibarr client
        
        Args:
            base_url: Base URL of Dolibarr API (e.g., http://server/api/index.php)
            api_key: Dolibarr API key
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'DOLAPIKEY': api_key,
            'Content-Type': 'application/json'
        })
    
    def normalize_phone(self, phone: str) -> str:
        """
        Normalize phone number by removing formatting
        
        Args:
            phone: Phone number string
            
        Returns:
            Normalized phone number (digits only)
        """
        # Remove all non-digit characters except +
        normalized = re.sub(r'[^\d+]', '', phone)
        # Remove leading + if present (for international numbers, you may want to keep it)
        # For now, we'll keep it simple and just use digits
        normalized = re.sub(r'\+', '', normalized)
        return normalized
    
    def search_customer_by_phone(self, phone: str, normalize: bool = True) -> Optional[Dict[str, Any]]:
        """
        Search for customer in Dolibarr by phone number
        
        Args:
            phone: Phone number to search for
            normalize: Whether to normalize the phone number before searching
            
        Returns:
            Customer dictionary if found, None otherwise
        """
        if normalize:
            phone = self.normalize_phone(phone)
        
        logger.info(f"Searching Dolibarr for phone number: {phone}")
        
        try:
            # Dolibarr API endpoint for searching thirdparties (customers)
            search_url = f"{self.base_url}/thirdparties"
            
            # Try multiple search approaches based on Dolibarr API version
            # Approach 1: Try with SQL filter (if supported)
            params_list = [
                {'sqlfilters': f"t.phone='{phone}' OR t.phone_mobile='{phone}'"},
                {'sqlfilters': f"t.phone LIKE '%{phone}%' OR t.phone_mobile LIKE '%{phone}%'"},
                {'phone': phone},
                {'phone_mobile': phone},
                {}  # Fallback: get all and filter locally
            ]
            
            for params in params_list:
                try:
                    # Add common parameters
                    search_params = {
                        'limit': 100,
                        'sortfield': 'rowid',
                        'sortorder': 'ASC',
                        **params
                    }
                    
                    response = self.session.get(search_url, params=search_params, timeout=self.timeout)
                    response.raise_for_status()
                    
                    result = response.json()
                    
                    # Handle different response formats
                    if isinstance(result, dict):
                        # Some versions return {'error': ...} or {'data': [...]}
                        if 'error' in result:
                            logger.debug(f"API returned error: {result.get('error')}")
                            continue
                        if 'data' in result:
                            customers = result['data']
                        else:
                            # Try to find list in response
                            customers = None
                            for key, value in result.items():
                                if isinstance(value, list):
                                    customers = value
                                    break
                            if customers is None:
                                continue
                    elif isinstance(result, list):
                        customers = result
                    else:
                        continue
                    
                    # Search through results for matching phone number
                    for customer in customers:
                        if not isinstance(customer, dict):
                            continue
                            
                        # Check various phone fields
                        customer_phone = str(customer.get('phone', '') or '')
                        customer_mobile = str(customer.get('phone_mobile', '') or '')
                        customer_fax = str(customer.get('fax', '') or '')
                        
                        # Normalize customer phone numbers for comparison
                        if normalize:
                            customer_phone = self.normalize_phone(customer_phone) if customer_phone else ''
                            customer_mobile = self.normalize_phone(customer_mobile) if customer_mobile else ''
                            customer_fax = self.normalize_phone(customer_fax) if customer_fax else ''
                        
                        # Check for exact or partial match
                        # Try exact match first, then partial
                        if (phone == customer_phone or phone == customer_mobile or phone == customer_fax):
                            logger.info(f"Found customer (exact match): {customer.get('name', 'Unknown')} (ID: {customer.get('id') or customer.get('rowid', 'N/A')})")
                            return customer
                        elif (phone in customer_phone or customer_phone in phone or
                              phone in customer_mobile or customer_mobile in phone or
                              phone in customer_fax or customer_fax in phone):
                            # Partial match - use if no exact match found
                            logger.info(f"Found customer (partial match): {customer.get('name', 'Unknown')} (ID: {customer.get('id') or customer.get('rowid', 'N/A')})")
                            return customer
                    
                    # If we got results but no match, stop trying other approaches
                    if customers:
                        break
                        
                except requests.exceptions.RequestException:
                    # Try next approach
                    continue
                except Exception as e:
                    logger.debug(f"Error with search approach: {e}")
                    continue
            
            logger.info("No customer found with matching phone number")
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error querying Dolibarr API: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error searching for customer: {e}")
            return None
    
    def get_customer_url(self, customer_id: int) -> str:
        """
        Generate URL for customer page in Dolibarr
        
        Args:
            customer_id: Customer ID in Dolibarr
            
        Returns:
            URL to customer page
        """
        # Extract base URL without /api/index.php
        base = self.base_url.replace('/api/index.php', '')
        return f"{base}/societe/card.php?id={customer_id}"
    
    def get_new_customer_url(self, phone: str = None) -> str:
        """
        Generate URL for new customer page in Dolibarr
        
        Args:
            phone: Optional phone number to pre-fill
            
        Returns:
            URL to new customer page
        """
        # Extract base URL without /api/index.php
        base = self.base_url.replace('/api/index.php', '')
        url = f"{base}/societe/card.php?action=create"
        if phone:
            url += f"&phone={phone}"
        return url

