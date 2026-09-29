# VDR Assistant — Team Member Setup

**Executive handover | Windows laptop fallback**

Each team member runs the application on their own laptop and queries the existing searchable VDR data in OpenAI. The original operator's laptop can be switched off. Documents do not need to be uploaded or prepared again.

This guide follows the setup that a colleague successfully completed, including opening a case and performing Q&A, as reported by the project owner. It covers access to existing published cases; it does not introduce shared hosting or user-role controls.

## Before starting — what the project owner provides

- The GitHub repository link and branch: **`Accepted-Development-Baseline`**.
- A privately shared ZIP of each complete, published case folder, containing both the original VDR and its sibling **`VDR Assistant`** folder.
- Access to the OpenAI project containing the prepared search data. Prefer a separate API key for each colleague in that project; usage is charged to the associated API billing account.

## 1. Install Python and VS Code

Install **Python 3.14.3, Windows 64-bit** to match the environment used for this handover. For Intel/AMD laptops, use the [official installer](https://www.python.org/ftp/python/3.14.3/python-3.14.3-amd64.exe). Tick **Add python.exe to PATH** and select **Install Now**.

Install VS Code and Microsoft's **Python** extension. Restart VS Code after installing Python. Python 3.14.3 is a reproducibility choice, not a claim that it is the latest release.

## 2. Download and open the application

On GitHub, select **`Accepted-Development-Baseline` → Code → Download ZIP**. Extract the ZIP fully. In VS Code, choose **File → Open Folder** and open the folder containing `requirements.txt`, `app`, and `src`.

## 3. Install the application dependencies

Open **Terminal → New Terminal** in VS Code, using PowerShell. Run these commands one at a time from the application folder:

```powershell
py -3.14 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m pip check
```

Expected final result: **No broken requirements found.** Streamlit and the other dependencies install together; no separate Streamlit installation is needed.

**If `py` is not recognized:** try `python --version`. If it shows `3.14.3`, use `python -m venv .venv` for the first command. If Python is also unavailable, the usual per-user installation can be used directly:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" -m venv .venv
```

If that location is unavailable, locate the installed Python before continuing. Most dependencies are unpinned, so a fresh installation may differ from the original environment.

## 4. Save the prepared case separately

Extract the privately shared case ZIP into **Documents → VDR Cases**, outside the application folder. Preserve the structure:

```text
VDR Cases/
    Example Case/
        VDR/                  Original documents
        VDR Assistant/        manifest.json and prepared artifacts
```

If using OneDrive, right-click the case folder → **Immer auf diesem Gerät behalten**. Wait for a solid green circle with a white check mark. Blue circular arrows mean synchronization is still in progress.

## 5. Tell the application where the case is

In VS Code's Explorer, right-click the application folder → **New File**. Create **`cases.local.json` beside `requirements.txt`**, then paste:

```json
{
  "cases": [
    {
      "case_id": "case-1",
      "vdr_folder": "C:/Users/YourName/Documents/VDR Cases/Example Case/VDR"
    }
  ]
}
```

Replace the example path with the colleague's actual original-document folder path. Use forward slashes and keep the quotation marks. Save with **Ctrl+S**.

**Different laptop paths are fine. Leave the manifest unchanged.** The application finds `VDR Assistant/manifest.json` beside the selected VDR folder and uses its existing remote IDs. For Q&A, the old root path stored inside the manifest does not need to match the new laptop.

## 6. Configure the OpenAI connection

Create **`.env` beside `requirements.txt`** and paste:

```dotenv
OPENAI_API_KEY=PASTE_THE_AUTHORIZED_API_KEY_HERE
OPENAI_MODEL=gpt-5.6-terra
CASE_REGISTRY_PATH=cases.local.json
```

Insert the authorized secret key and save. Use the variable names exactly as shown. The model matches the configuration used for this setup. The API key is different from the vector-store ID; **`VECTOR_STORE_ID` and `VDR_FOLDER` are not needed here** because case selection supplies them.

## 7. Start the application and check Q&A

Run in the VS Code PowerShell terminal:

```powershell
& .\.venv\Scripts\python.exe -m streamlit run app/main.py --server.address 127.0.0.1
```

If Streamlit asks for an email address, leave it blank and press **Enter**. Open [the local application](http://127.0.0.1:8501), find the prepared case on the landing page, and click **Open VDR Workspace**. Q&A is selected by default. Ask a familiar question and confirm that the answer shows its cited-source summary and that **Evidence** and **Verified quotations** appear in the contextual panel.

Analyst, Researcher, and Summarize are currently placeholder work modes. They do not provide working analytical, external-research, or summarization operations in this baseline.

**Everyday use:** reopen the application folder in VS Code and run the same launch command. Keep the terminal running; stop with **Ctrl+C**. Restart after changing `.env`. Internet access and available OpenAI API quota are required.

## Operating boundaries

Keep credentials and private case files out of GitHub. Use this fallback for Q&A on published snapshots; preparation and ingestion remain with the designated operator. The MVP has no enforced separation between operator and ordinary-user roles. Do not edit sealed manifests or re-upload the copied case.

For troubleshooting and maintained technical detail, see the [development guide](development.md) and [case/snapshot model](architecture/case-and-snapshot-model.md).
