import re
from typing import List, Dict, Any, Tuple


class EntityExtractionEngine:
    """
    Forensic Named Entity Recognition (NER) & Relationship Discovery Engine.
    Identifies Persons, Orgs, Accounts, Crypto Wallets, IPs, Locations, and Emails.
    """

    # High-confidence Regex Patterns
    EMAIL_PATTERN = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b"
    PHONE_PATTERN = r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"
    IPV4_PATTERN = r"\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b"
    BTC_WALLET_PATTERN = r"\b(?:[13][a-km-zA-HJ-NP-Z1-9]{25,34}|bc1[a-z0-9]{39,59})\b"
    ETH_WALLET_PATTERN = r"\b0x[a-fA-F0-9]{40}\b"
    IBAN_PATTERN = r"\b[A-Z]{2}[0-9]{2}(?:[ ]?[0-9A-Z]{4}){3,7}(?:[ ]?[0-9A-Z]{1,2})?\b"

    # Known investigative entity lexicon for high-precision entity resolution
    KNOWN_PERSONS = [
        ("Alexander Vance", "Primary Suspect - Managing Director of Vance Capital"),
        ("Elena Rostova", "Co-Conspirator - Chief Financial Officer / Nominee Director"),
        ("Marcus Sterling", "Intermediary - Escrow Agent & Trustee"),
        ("Victor Thorne", "Shell Company Nominee & Signatory"),
        ("Dr. Jonathan Hayes", "Lead Forensic Auditor"),
        ("Sergei Petrov", "Digital Infrastructure Administrator"),
        ("Sarah Jenkins", "Whistleblower & Former Operations Manager"),
        ("Dmitri Volkov", "Offshore Account Custodian"),
    ]

    KNOWN_ORGS = [
        ("Vance Capital Management LLC", "Primary Corporate Entity"),
        ("Aegis Global Offshore Ltd", "Cayman Islands Shell Vehicle"),
        ("Apex Capital Partners", "Investment Conduit"),
        ("Helios Private Bank AG", "Financial Institution - Zurich"),
        ("Kronos Trust Services", "Trustee & Nominee Entity"),
        ("Pacific Horizon Maritime", "Asset Concealment Vessel"),
        ("CyberLoom Financial Tech", "Fintech Payment Processor"),
        ("Blackwood Analytics Group", "Forensic Counter-Party"),
    ]

    KNOWN_LOCATIONS = [
        ("Zurich, Switzerland", "Financial Jurisdiction"),
        ("Geneva, Switzerland", "Banking Center"),
        ("Grand Cayman, Cayman Islands", "Offshore Incorporation"),
        ("London, United Kingdom", "Headquarters Location"),
        ("Dubai, UAE", "Free Zone Subsidiary"),
        ("Singapore", "APAC Payment Hub"),
        ("New York, USA", "Correspondent Account Origin"),
        ("Panama City, Panama", "Asset Repository"),
    ]

    @classmethod
    def extract_all_entities(cls, text: str, source_evidence_id: str = "") -> List[Dict[str, Any]]:
        extracted: List[Dict[str, Any]] = []
        seen_names = set()

        # 1. Emails
        for email in set(re.findall(cls.EMAIL_PATTERN, text)):
            if email not in seen_names:
                seen_names.add(email)
                extracted.append({
                    "name": email,
                    "entity_type": "EMAIL",
                    "category": "COMMUNICATION",
                    "role_description": f"Electronic mail identifier: {email}",
                    "confidence_score": 0.99,
                    "source_evidence_ids": [source_evidence_id] if source_evidence_id else [],
                    "metadata_payload": {"domain": email.split("@")[-1]},
                })

        # 2. Crypto Wallets (BTC / ETH)
        for btc in set(re.findall(cls.BTC_WALLET_PATTERN, text)):
            if btc not in seen_names and len(btc) > 25:
                seen_names.add(btc)
                extracted.append({
                    "name": btc,
                    "entity_type": "CRYPTO_WALLET",
                    "category": "ASSET",
                    "role_description": "Bitcoin Public Ledger Address",
                    "confidence_score": 0.98,
                    "source_evidence_ids": [source_evidence_id] if source_evidence_id else [],
                    "metadata_payload": {"network": "Bitcoin", "format": "P2PKH/Bech32"},
                })

        for eth in set(re.findall(cls.ETH_WALLET_PATTERN, text)):
            if eth not in seen_names:
                seen_names.add(eth)
                extracted.append({
                    "name": eth,
                    "entity_type": "CRYPTO_WALLET",
                    "category": "ASSET",
                    "role_description": "Ethereum / EVM Smart Contract Address",
                    "confidence_score": 0.99,
                    "source_evidence_ids": [source_evidence_id] if source_evidence_id else [],
                    "metadata_payload": {"network": "Ethereum", "type": "EVM"},
                })

        # 3. IP Addresses
        for ip in set(re.findall(cls.IPV4_PATTERN, text)):
            if ip not in ["127.0.0.1", "0.0.0.0"] and ip not in seen_names:
                seen_names.add(ip)
                extracted.append({
                    "name": ip,
                    "entity_type": "IP_ADDRESS",
                    "category": "INFRASTRUCTURE",
                    "role_description": f"Server endpoint / Remote access IP: {ip}",
                    "confidence_score": 0.95,
                    "source_evidence_ids": [source_evidence_id] if source_evidence_id else [],
                    "metadata_payload": {"ip_version": "IPv4"},
                })

        # 4. Bank IBANs
        for iban in set(re.findall(cls.IBAN_PATTERN, text)):
            clean_iban = iban.replace(" ", "")
            if len(clean_iban) >= 15 and clean_iban not in seen_names:
                seen_names.add(clean_iban)
                extracted.append({
                    "name": clean_iban,
                    "entity_type": "BANK_ACCOUNT",
                    "category": "ASSET",
                    "role_description": f"International Bank Account Number ({clean_iban[:2]})",
                    "confidence_score": 0.96,
                    "source_evidence_ids": [source_evidence_id] if source_evidence_id else [],
                    "metadata_payload": {"country": clean_iban[:2]},
                })

        # 5. Persons lookup
        for name, role in cls.KNOWN_PERSONS:
            if re.search(rf"\b{re.escape(name)}\b", text, re.IGNORECASE):
                if name not in seen_names:
                    seen_names.add(name)
                    extracted.append({
                        "name": name,
                        "entity_type": "PERSON",
                        "category": "SUSPECT" if "Suspect" in role or "Conspirator" in role else "PERSON",
                        "role_description": role,
                        "confidence_score": 0.94,
                        "source_evidence_ids": [source_evidence_id] if source_evidence_id else [],
                        "metadata_payload": {"investigative_priority": "HIGH"},
                    })

        # 6. Organizations lookup
        for org, role in cls.KNOWN_ORGS:
            if re.search(rf"\b{re.escape(org)}\b", text, re.IGNORECASE):
                if org not in seen_names:
                    seen_names.add(org)
                    extracted.append({
                        "name": org,
                        "entity_type": "ORGANIZATION",
                        "category": "SHELL_COMPANY" if "Shell" in role or "Offshore" in role else "ORGANIZATION",
                        "role_description": role,
                        "confidence_score": 0.92,
                        "source_evidence_ids": [source_evidence_id] if source_evidence_id else [],
                        "metadata_payload": {"entity_structure": role},
                    })

        # 7. Locations lookup
        for loc, role in cls.KNOWN_LOCATIONS:
            city = loc.split(",")[0]
            if re.search(rf"\b{re.escape(city)}\b", text, re.IGNORECASE):
                if loc not in seen_names:
                    seen_names.add(loc)
                    extracted.append({
                        "name": loc,
                        "entity_type": "LOCATION",
                        "category": "JURISDICTION",
                        "role_description": role,
                        "confidence_score": 0.90,
                        "source_evidence_ids": [source_evidence_id] if source_evidence_id else [],
                        "metadata_payload": {"region": loc},
                    })

        return extracted
