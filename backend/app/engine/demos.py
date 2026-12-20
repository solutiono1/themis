"""Realistic enterprise demo scenarios for Pre-Shipment and Cargo Claim workflows."""

from __future__ import annotations

from typing import Any

DEMO_SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "clean_electronics_shipment",
        "workflow": "shipment_audit",
        "label": "Clean Electronics Shipment (Shenzhen -> Rotterdam)",
        "expected_verdict": "APPROVE",
        "payload": {
            "case_ref": "SHP-2026-8841",
            "supplier_name": "Delta Precision Photonics Ltd.",
            "supplier_domain": "deltaphotonics-example.com",
            "origin_country": "CN",
            "origin_port": "Yantian / Shenzhen",
            "destination_port": "Rotterdam",
            "shipment_date": "2026-12-10",
            "declared_value_usd": 42500.0,
            "currency": "USD",
            "invoice_text": (
                "COMMERCIAL INVOICE INV-8841 | Seller: Delta Precision Photonics Ltd. "
                "| Port of Loading: Yantian | Port of Discharge: Rotterdam | "
                "Incoterms: CIF Rotterdam | Total: USD 42,500.00 | Clean container seal #YT90211."
            ),
            "line_items": [
                {
                    "sku": "DPP-OPT-400",
                    "description": "Industrial Optical Inspection Sensor Array",
                    "hs_code": "9031.49",
                    "quantity": 50,
                    "unit_price_usd": 650.0,
                    "declared_total_usd": 32500.0,
                },
                {
                    "sku": "DPP-PSU-24V",
                    "description": "DIN-Rail Regulated Power Modules (24V)",
                    "hs_code": "8504.40",
                    "quantity": 200,
                    "unit_price_usd": 50.0,
                    "declared_total_usd": 10000.0,
                },
            ],
            "attachments": [
                {
                    "filename": "pallet_qa_inspection.jpg",
                    "mime_type": "image/jpeg",
                    "role": "inspection_photo",
                    "text_content": "authentic-camera-metadata-qa-pass",
                }
            ],
            "enforce_tee": True,
            "encrypt_vault": True,
            "demo_scenario": "clean_electronics_shipment",
        },
    },
    {
        "id": "forged_bol_shell_supplier",
        "workflow": "shipment_audit",
        "label": "Forged Bill of Lading + Shell Supplier (High Risk)",
        "expected_verdict": "REJECT",
        "payload": {
            "case_ref": "SHP-2026-9914",
            "supplier_name": "Apex Horizon Global Trading FZE",
            "supplier_domain": "apexhorizonglobal-pay.xyz",
            "origin_country": "AE",
            "origin_port": "Jebel Ali",
            "destination_port": "Felixstowe",
            "shipment_date": "2026-12-11",
            "declared_value_usd": 185000.0,
            "currency": "USD",
            "invoice_text": (
                "COMMERCIAL INVOICE INV-9914 | URGENT WIRE CHANGE TO OFFSHORE ACCOUNT | "
                "Goods: Industrial Lithium Battery Racks | HS: 3926.90 (Plastic Articles) | "
                "Total Declared: USD 185,000.00 | Bill of Lading attached."
            ),
            "line_items": [
                {
                    "sku": "BAT-LI-900",
                    "description": "High-Capacity Lithium-Ion Rack Modules",
                    "hs_code": "3926.90",
                    "quantity": 100,
                    "unit_price_usd": 1400.0,
                    "declared_total_usd": 185000.0,
                }
            ],
            "attachments": [
                {
                    "filename": "bol_stamped_scan_edited.png",
                    "mime_type": "image/png",
                    "role": "bill_of_lading",
                    "text_content": "synthetic-stamp-splice-detected",
                },
                {
                    "filename": "warehouse_loading_photo.png",
                    "mime_type": "image/png",
                    "role": "inspection_photo",
                    "text_content": "ai-generated-cargo-pallet",
                },
            ],
            "enforce_tee": True,
            "encrypt_vault": True,
            "demo_scenario": "forged_bol_shell_supplier",
        },
    },
    {
        "id": "ai_hail_damage_claim",
        "workflow": "claim_audit",
        "label": "AI-Edited Hail & Water Cargo Claim (SIU Escalation)",
        "expected_verdict": "ESCALATE_SIU",
        "payload": {
            "case_ref": "CLM-2026-4410",
            "claimant_name": "Meridian Cold-Chain Imports LLC",
            "vendor_name": "QuickFix Marine & Container Repair",
            "policy_number": "MAR-POL-77312",
            "incident_date": "2026-12-08",
            "incident_location": "Port of Long Beach, CA",
            "claimed_cause": "Severe hailstorm and flash flood roof breach during yard staging",
            "claimed_amount_usd": 64800.0,
            "claim_narrative": (
                "Container #MSCU482910 suffered severe hail impact and water intrusion "
                "during storm on 2026-12-08 at Long Beach terminal. Full electronic pallet "
                "loss claimed alongside emergency structural weld quote."
            ),
            "repair_invoice_text": (
                "REPAIR & DISPOSAL INVOICE #QF-209 | Vendor: QuickFix Marine & Container Repair "
                "| Emergency Roof Reseal + Electronics Salvage | Subtotal: $51,000 | Total Due: $64,800."
            ),
            "line_items": [
                {
                    "sku": "REP-ROOF-01",
                    "description": "Emergency Container Roof Panel & Weld",
                    "hs_code": "",
                    "quantity": 1,
                    "unit_price_usd": 12000.0,
                    "declared_total_usd": 19800.0,
                },
                {
                    "sku": "LOSS-INV-02",
                    "description": "Water-Damaged Cold-Chain Sensors (Total Loss)",
                    "hs_code": "",
                    "quantity": 30,
                    "unit_price_usd": 1300.0,
                    "declared_total_usd": 45000.0,
                },
            ],
            "attachments": [
                {
                    "filename": "container_hail_damage_01.png",
                    "mime_type": "image/png",
                    "role": "damage_photo",
                    "text_content": "ai-edited-hail-dents-diffusion-artifacts",
                },
                {
                    "filename": "quickfix_invoice_scan.jpg",
                    "mime_type": "image/jpeg",
                    "role": "invoice",
                    "text_content": "tampered-font-total-mismatch",
                },
            ],
            "enforce_tee": True,
            "encrypt_vault": True,
            "demo_scenario": "ai_hail_damage_claim",
        },
    },
]


def get_demo_scenario(scenario_id: str) -> dict[str, Any] | None:
    """Return a demo scenario dict by its identifier."""
    for item in DEMO_SCENARIOS:
        if item["id"] == scenario_id:
            return item
    return None
