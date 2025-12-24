# Adding New Regulators

This system is designed to support **multiple financial regulators** (e.g., RBI, SEBI, IRDAI) without requiring changes to the core AI pipeline.  
New regulators can be added by implementing a **connector module** that conforms to a standard interface.

---

## Design Principle

The architecture follows **separation of responsibilities**:

- **Connector modules** are responsible for:
  - Scraping regulator-specific websites
  - Detecting newly published circulars
  - Outputting data in a standardized format

- **`main.py`** is responsible for:
  - Discovering all available connectors dynamically
  - Running AI-based classification and analysis
  - Persisting results to regulator-specific JSON files

As a result, adding a new regulator does **not** require modifying `main.py`.

---

## Folder Structure

All regulator connectors must be placed inside the `connectors/` directory:

```
connectors/
├── rbi.py
├── sebi.py
├── irda.py
└── __init__.py
```

Each file represents one regulator.

---

## Step-by-Step: Adding a New Regulator

### 1. Create a new connector file

Create a new Python file in the `connectors/` directory.

Example for SEBI:

```
connectors/sebi.py
```

---

### 2. Define the connector class

Each connector file **must define one class** named using the convention:

```
<REGULATOR_NAME>Connector
```

Example:

```python
class SEBIConnector:
    def fetch_new_circulars(self):
        ...
```

---

### 3. Implement `fetch_new_circulars()`

Each connector must implement the method:

```python
fetch_new_circulars() -> list[dict]
```

This method should:
- Scrape the regulator’s website
- Detect circulars published **after the latest saved date**
- Return a list of circulars in the **standard schema**

---

### 4. Required output schema

Each circular must be returned as a dictionary with the following fields **in the same order**:

```python
{
    "regulator": "SEBI",
    "source": "notification",
    "title": "...",
    "pdf_url": "...",
    "published_date": "dd/mm/yyyy",
    "discovered_at": "ISO-8601 timestamp"
}
```

This schema ensures compatibility with the AI pipeline and persistence layer.

---

### 5. No changes required in `main.py`

Once the connector file is added:

```bash
python main.py
```

The system will automatically:
- Detect the new connector
- Process its circulars
- Create a regulator-specific output file:

```
sebi_circulars.json
```

---

## Example Minimal Connector (Skeleton)

```python
from datetime import datetime

class SEBIConnector:
    def fetch_new_circulars(self):
        discovered_at = datetime.utcnow().isoformat() + "Z"

        return [
            {
                "regulator": "SEBI",
                "source": "notification",
                "title": "Sample SEBI Circular Title",
                "pdf_url": "https://example.com/sample.pdf",
                "published_date": "01/01/2025",
                "discovered_at": discovered_at
            }
        ]
```

---

## Benefits of This Design

- **Extensible**: New regulators can be added without touching core logic
- **Scalable**: Same AI pipeline reused across regulators
- **Maintainable**: Regulator-specific logic is isolated
- **Assignment-aligned**: Clearly demonstrates modularity and separation of concerns

---

## Summary

To add a new regulator:
1. Create a new connector file in `connectors/`
2. Define a `<REGULATOR>Connector` class
3. Implement `fetch_new_circulars()` using the standard schema
4. Run `main.py`

No other changes are required.
