# 📧 Email Dataset Options for Performance Testing

**Purpose**: Test your Email Knowledge Base POC with real email data (100+ emails with attachments)

---

## 🎯 Recommended Options

### **Option 1: EDRM Enron Dataset (BEST FOR YOUR USE CASE)**

**✅ Recommended** - Includes emails with actual attachments

**Download Sources:**

1. **Internet Archive (Full Dataset)**
   - URL: https://archive.org/details/edrm.enron.email.data.set.v2.xml
   - Size: 73.7 GB (XML format with attachments)
   - Format: XML files with embedded attachments
   - Contains: All emails with attachments included

2. **EnronData.org (PST Format)**
   - URL: http://enrondata.org/
   - Size: 734 MB compressed (8.6 GB uncompressed)
   - Format: PST files (Microsoft Outlook format)
   - Contains: 148 PSTs by custodian with folder structure
   - **Perfect for your Microsoft Outlook-based POC!**

3. **TREC Legal Helpers**
   - URL: https://trec-legal.umiacs.umd.edu/corpora/trec/legal10/
   - Purpose: Tools to identify and download subsets of EDRM v2

**Pros:**
- ✅ Real emails with actual attachments (PDFs, DOCX, etc.)
- ✅ PST format matches your Microsoft Outlook schema
- ✅ Can extract just 100 emails for testing
- ✅ Industry-standard dataset for email research
- ✅ Well-documented and widely used

**Cons:**
- ⚠️ Large download size (use PST version - only 734 MB compressed)
- ⚠️ Need to extract subset of 100 emails

---

### **Option 2: CMU Enron Dataset (NO ATTACHMENTS)**

**Download:**
- URL: https://www.cs.cmu.edu/~enron/
- File: `enron_mail_20150507.tar.gz` (1.7 GB)
- Contains: ~500,000 emails from 150 users
- Format: Plain text files in folder structure

**Pros:**
- ✅ Smaller download (1.7 GB)
- ✅ Easy to parse (text files)
- ✅ Well-structured folders

**Cons:**
- ❌ **NO ATTACHMENTS** (not ideal for your POC)
- ⚠️ Would only test email body indexing, not PDF/DOCX parsing

---

### **Option 3: OpenIntro Email50 Dataset**

**Download:**
- URL: https://www.openintro.org/data/index.php?data=email50
- Contains: 50 emails
- Format: CSV with metadata about attachments

**Pros:**
- ✅ Small, manageable size
- ✅ Quick to test

**Cons:**
- ❌ Only 50 emails (you wanted 100)
- ❌ Metadata about attachments, not actual files
- ⚠️ Limited for performance testing

---

## 🚀 Recommended Approach

### **Best Solution: Use EDRM PST Dataset**

Here's how to use the PST dataset from EnronData.org:

#### **Step 1: Download PST Dataset**

```bash
# Download the compressed archive (734 MB)
cd ~/Downloads
wget http://enrondata.org/edo-enron-email-pst-complete.7z

# Or use curl
curl -O http://enrondata.org/edo-enron-email-pst-complete.7z
```

#### **Step 2: Extract PST Files**

```bash
# Install 7z if needed
brew install p7zip  # macOS
# sudo apt-get install p7zip-full  # Linux

# Extract
7z x edo-enron-email-pst-complete.7z
```

#### **Step 3: Process PST Files with Python**

You'll need to read PST files and convert to your Outlook format. Here's a helper script:

```python
# install: pip install pypff

import pypff
import json
from datetime import datetime

def extract_emails_from_pst(pst_file_path, max_emails=100):
    """Extract emails from PST file"""
    pst = pypff.file()
    pst.open(pst_file_path)

    root = pst.get_root_folder()
    emails = []

    def process_folder(folder, emails_list, max_count):
        if len(emails_list) >= max_count:
            return

        for message in folder.sub_messages:
            if len(emails_list) >= max_count:
                break

            try:
                email_data = {
                    "id": str(message.identifier),
                    "subject": message.get_subject(),
                    "sender": message.get_sender_name(),
                    "sender_email": message.get_sender_email_address(),
                    "body": message.get_plain_text_body(),
                    "date": str(message.get_client_submit_time()),
                    "has_attachments": message.number_of_attachments > 0,
                    "attachments": []
                }

                # Extract attachments
                for i in range(message.number_of_attachments):
                    attachment = message.get_attachment(i)
                    att_data = {
                        "name": attachment.get_name(),
                        "size": attachment.get_size(),
                        "data": attachment.read_buffer(attachment.get_size())
                    }
                    email_data["attachments"].append(att_data)

                emails_list.append(email_data)

            except Exception as e:
                print(f"Error processing message: {e}")
                continue

        # Process subfolders
        for subfolder in folder.sub_folders:
            process_folder(subfolder, emails_list, max_count)

    process_folder(root, emails, max_emails)
    pst.close()

    return emails

# Usage
emails = extract_emails_from_pst("path/to/enron.pst", max_emails=100)
print(f"Extracted {len(emails)} emails")
```

---

## 🔧 Alternative: Generate Realistic Test Data

If downloading large datasets is not feasible, I can help you **generate 100 realistic test emails with PDF/DOCX attachments** using your existing mock data generator:

```python
# Enhanced version of your MockOutlookDataGenerator
# This would create 100 emails with actual PDF/DOCX attachments

def generate_test_dataset(num_emails=100):
    """Generate 100 realistic test emails with attachments"""

    emails = []
    for i in range(num_emails):
        email = MockOutlookDataGenerator.generate_email()

        # Ensure some emails have attachments
        if i % 3 == 0:  # 33% have PDF attachments
            email = generate_email_with_pdf()
        elif i % 5 == 0:  # 20% have DOCX attachments
            email = generate_email_with_docx()

        emails.append(email)

    return emails
```

This would give you:
- ✅ 100 test emails
- ✅ Realistic content and metadata
- ✅ Actual PDF, DOCX, XLSX attachments
- ✅ No download required
- ✅ Customizable for your specific test scenarios

---

## 📊 Performance Testing Script

Once you have the dataset, use this script to test performance:

```bash
#!/bin/bash
# performance_test.sh

echo "Email Knowledge Base - Performance Test"
echo "========================================"
echo ""

# Test with 100 emails
NUM_EMAILS=100

echo "Testing with $NUM_EMAILS emails..."
echo ""

# 1. Index emails
echo "Step 1: Indexing emails..."
time python3 ./venv/bin/python3 batch_index_emails.py --emails $NUM_EMAILS

# 2. Query performance
echo ""
echo "Step 2: Query performance (10 queries)..."
time python3 ./venv/bin/python3 benchmark_queries.py --queries 10

# 3. CRUD operations
echo ""
echo "Step 3: CRUD operations performance..."
time python3 ./venv/bin/python3 benchmark_crud.py --operations 50

echo ""
echo "Performance test complete!"
```

---

## 📈 Expected Performance Metrics

Based on your current implementation, here's what to expect with 100 emails:

| Operation | Expected Time | Notes |
|-----------|--------------|-------|
| **Index 100 emails** | 50-100 seconds | ~0.5-1s per email |
| **Single query** | 3-5 seconds | With LLM response |
| **Vector search only** | 10-50ms | Without LLM |
| **Update 1 email** | < 1 second | Delete + insert |
| **Delete 1 email** | < 100ms | Targeted removal |

**With Attachments:**
| Operation | Expected Time | Notes |
|-----------|--------------|-------|
| **Index email + PDF** | 1-2 seconds | Includes parsing |
| **Index email + DOCX** | 0.8-1.5 seconds | Lighter than PDF |
| **Search PDF content** | 3-5 seconds | Same as email |

---

## 🎯 Recommendation Summary

**For your POC, I recommend:**

1. **Download EDRM PST dataset** (734 MB compressed)
   - http://enrondata.org/edo-enron-email-pst-complete.7z

2. **Extract 100 emails** from PST files using `pypff`

3. **Convert to your Outlook format** (already defined in your schemas)

4. **Index and test** with your existing implementation

**OR**

**Generate synthetic test data** using enhanced mock generator (faster, no download, customizable)

---

## 📝 Next Steps

Would you like me to:

1. **Create a script to download and extract 100 emails from EDRM dataset?**
2. **Enhance your mock data generator to create 100 realistic emails with real attachments?**
3. **Create a performance benchmarking script for testing with 100 emails?**

Let me know which approach you prefer!

---

## 📚 References

- EDRM Enron Dataset: https://archive.org/details/edrm.enron.email.data.set.v2.xml
- EnronData.org: http://enrondata.org/
- CMU Enron Dataset: https://www.cs.cmu.edu/~enron/
- TREC Legal Tools: https://trec-legal.umiacs.umd.edu/corpora/trec/legal10/
- EnronData Documentation: https://enrondata.readthedocs.io/

---

**Status**: Ready to download and test with real email data! 🚀
