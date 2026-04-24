import pandas as pd
from collections import defaultdict
import json
import requests
import io

def load_data_from_sharepoint(get_graph_access_token, _graph_get_site, _graph_resolve_drive_id, SHAREPOINT_DOCUMENT_LIBRARY, folder_path="Data Exports"):
    """
    Load all CSV data from SharePoint folder structure.
    Returns dict of DataFrames keyed by file name.
    """
    try:
        print(f"📥 Loading data from SharePoint: {folder_path}")
        
        # Get Graph access token
        graph_token, error = get_graph_access_token()
        if not graph_token:
            return {"success": False, "message": f"Failed to get Graph token: {error}"}
        
        # Resolve site and drive
        site = _graph_get_site(graph_token)
        site_id = site.get('id')
        drive_id = _graph_resolve_drive_id(graph_token, site_id, SHAREPOINT_DOCUMENT_LIBRARY)
        
        # List all files in the folder recursively
        files_url = f"https://graph.microsoft.com/v1.0/sites/{site_id}/drives/{drive_id}/root:/{folder_path}:/children?$expand=listItem"
        files = []
        r = requests.get(files_url, headers={'Authorization': f'Bearer {graph_token}'})
        if r.status_code != 200:
            return {"success": False, "message": f"Failed to list files: {r.text}"}
        
        items = r.json().get('value', [])
        for item in items:
            if item.get('file'):
                files.append(item)
            # Handle subfolders recursively if needed (simplified for now)
        
        # Download and load CSVs
        data = {}
        for file_item in files:
            file_name = file_item['name']
            if file_name.endswith('.csv'):
                download_url = file_item['@microsoft.graph.downloadUrl']
                r = requests.get(download_url)
                if r.status_code == 200:
                    df = pd.read_csv(io.StringIO(r.text))
                    data[file_name] = df
                    print(f"✅ Loaded {file_name} from SharePoint ({len(df)} rows)")
                else:
                    print(f"❌ Failed to download {file_name}")
        
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "message": f"Error loading from SharePoint: {str(e)}"}

def process_oos_recommendations(get_graph_access_token, _graph_get_site, _graph_resolve_drive_id, SHAREPOINT_DOCUMENT_LIBRARY):
    """
    Read SharePoint data, process OOS one by one with recommendations,
    detect recurring cases.
    """
    load_result = load_data_from_sharepoint(get_graph_access_token, _graph_get_site, _graph_resolve_drive_id, SHAREPOINT_DOCUMENT_LIBRARY)
    if not load_result["success"]:
        return load_result
    
    data = load_result["data"]
    
    # Assume LIMS-test-results.csv contains OOS
    if "LIMS-test-results.csv" not in data:
        return {"success": False, "message": "No LIMS test results found in SharePoint"}
    
    lims_df = data["LIMS-test-results.csv"]
    
    # Find OOS cases
    oos_cases = lims_df[lims_df['Status'] == 'OOS'].to_dict('records')
    
    # Detect recurring cases
    recurring = defaultdict(list)
    for case in oos_cases:
        key = (case['Test_Name'], case['Product_ID'])  # Example key for recurrence
        recurring[key].append(case)
    
    recurring_cases = [k for k, v in recurring.items() if len(v) > 1]
    
    # Generate recommendations one by one
    recommendations = []
    for i, case in enumerate(oos_cases, 1):
        recommendation = generate_recommendation(case)  # Implement this function
        recommendations.append({
            "case_number": i,
            "case": case,
            "recommendation": recommendation
        })
    
    return {
        "success": True,
        "total_oos": len(oos_cases),
        "recommendations": recommendations,
        "recurring_cases": recurring_cases
    }

def generate_recommendation(oos_case):
    test_name = oos_case['Test_Name']
    value = oos_case['Result_Value']
    min_spec = oos_case['Min_Spec']
    max_spec = oos_case['Max_Spec']
    
    if value < min_spec:
        reason = "Value below minimum specification"
        action = "Check raw material quality and process parameters"
    else:
        reason = "Value above maximum specification"
        action = "Review equipment calibration and operator training"
    
    return f"For {test_name} (Value: {value}, Specs: {min_spec}-{max_spec}): {reason}. Recommended action: {action}"
