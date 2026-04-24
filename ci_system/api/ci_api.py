"""
CI API - RESTful API for Continuous Improvement Project Management
Week 1, Task 3: CI State Management & API Scaffolding

This module provides:
1. GET /ci - List all CI projects
2. GET /ci/{id} - Get detailed status of a single CI project
3. POST /ci/{id}/update - Submit notes for Do, Check, and Act phases
"""

import sys
import os
from datetime import datetime
from flask import Flask, jsonify, request

# Add the core directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'core'))

from ci_project_manager import CIProjectManager
from ai_analysis_engine import AIAnalysisEngine


app = Flask(__name__)

# Initialize managers
project_manager = CIProjectManager()
ai_engine = AIAnalysisEngine(use_mock_llm=True)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'CI API',
        'version': '1.0.0'
    })


@app.route('/ci', methods=['GET'])
def list_ci_projects():
    """
    GET /ci - List all CI projects

    Query Parameters:
    - sort: Sort by priority, date, status (optional)
    - status: Filter by status (optional)
    - limit: Limit number of results (optional)
    """
    try:
        # Get query parameters
        sort_by = request.args.get('sort', 'date')
        status_filter = request.args.get('status')
        limit = request.args.get('limit', type=int)

        # Get all projects
        projects = project_manager.list_ci_projects()

        # Apply status filter
        if status_filter:
            projects = [p for p in projects if p['status'] == status_filter]

        # Apply sorting
        if sort_by == 'priority':
            projects.sort(
                key=lambda x: x.get(
                    'priority_scores',
                    {}).get(
                    'overall_percentage',
                    0),
                reverse=True)
        elif sort_by == 'status':
            projects.sort(key=lambda x: x['status'])
        else:  # Default: sort by date
            projects.sort(key=lambda x: x['created_at'], reverse=True)

        # Apply limit
        if limit:
            projects = projects[:limit]

        # Format response
        response = {
            'total_projects': len(projects),
            'projects': []
        }

        for project in projects:
            project_summary = {
                'project_id': project['project_id'],
                'created_at': project['created_at'],
                'status': project['status'],
                'oos_case': {
                    'sample_id': project['oos_case']['sample_id'],
                    'test_name': project['oos_case']['test_name'],
                    'test_value': project['oos_case']['test_value'],
                    'test_unit': project['oos_case']['test_unit'],
                    'status': project['oos_case']['status']
                },
                'priority_scores': project.get('priority_scores', {})
            }
            response['projects'].append(project_summary)

        return jsonify(response), 200

    except Exception as e:
        return jsonify({
            'error': 'Failed to list CI projects',
            'message': str(e)
        }), 500


@app.route('/ci/<project_id>', methods=['GET'])
def get_ci_project(project_id):
    """
    GET /ci/{id} - Get detailed status of a single CI project

    Args:
        project_id: The CI project ID
    """
    try:
        project = project_manager.get_ci_project(project_id)

        if not project:
            return jsonify({
                'error': 'Project not found',
                'project_id': project_id
            }), 404

        # Format detailed response
        response = {
            'project_id': project['project_id'],
            'created_at': project['created_at'],
            'status': project['status'],
            'oos_case': project['oos_case'],
            'equipment_id': project.get('equipment_id'),
            'priority_scores': project.get('priority_scores', {}),
            'pdca_cycle': project['pdca_cycle'],
            'operator_notes': project.get('operator_notes', []),
            'attachments': project.get('attachments', [])
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({
            'error': 'Failed to get CI project',
            'message': str(e)
        }), 500


@app.route('/ci/<project_id>/update', methods=['POST'])
def update_ci_project(project_id):
    """
    POST /ci/{id}/update - Submit notes for Do, Check, and Act phases

    Request Body:
    {
        "phase": "do|check|act",
        "notes": "User notes for the phase",
        "actions": ["action1", "action2"],
        "status": "completed|in_progress|pending"
    }
    """
    try:
        # Validate project exists
        project = project_manager.get_ci_project(project_id)
        if not project:
            return jsonify({
                'error': 'Project not found',
                'project_id': project_id
            }), 404

        # Get request data
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'No data provided'
            }), 400

        phase = data.get('phase')
        notes = data.get('notes', '')
        actions = data.get('actions', [])
        status = data.get('status', 'in_progress')

        # Validate phase
        valid_phases = ['do', 'check', 'act']
        if phase not in valid_phases:
            return jsonify({
                'error': 'Invalid phase',
                'valid_phases': valid_phases
            }), 400

        # Prepare updates
        updates = {}

        # Update PDCA cycle
        pdca_updates = project['pdca_cycle'].copy()

        if phase == 'do':
            pdca_updates['do'] = {
                'status': status,
                'actions_taken': actions,
                'notes': notes,
                'started_at': project['pdca_cycle'].get(
                    'do',
                    {}).get('started_at') or datetime.now().isoformat(),
                'completed_at': datetime.now().isoformat() if status == 'completed' else None}
            if status == 'completed':
                pdca_updates['check'] = {
                    'status': 'pending',
                    'started_at': None,
                    'completed_at': None
                }

        elif phase == 'check':
            pdca_updates['check'] = {
                'status': status,
                'results_analysis': actions,
                'notes': notes,
                'started_at': project['pdca_cycle'].get(
                    'check',
                    {}).get('started_at') or datetime.now().isoformat(),
                'completed_at': datetime.now().isoformat() if status == 'completed' else None}
            if status == 'completed':
                pdca_updates['act'] = {
                    'status': 'pending',
                    'started_at': None,
                    'completed_at': None
                }

        elif phase == 'act':
            pdca_updates['act'] = {
                'status': status,
                'corrective_actions': actions,
                'notes': notes,
                'started_at': project['pdca_cycle'].get(
                    'act',
                    {}).get('started_at') or datetime.now().isoformat(),
                'completed_at': datetime.now().isoformat() if status == 'completed' else None}

        updates['pdca_cycle'] = pdca_updates

        # Update overall project status
        if status == 'completed':
            if phase == 'do':
                updates['status'] = 'CHECK'
            elif phase == 'check':
                updates['status'] = 'ACT'
            elif phase == 'act':
                updates['status'] = 'COMPLETED'

        # Add operator note
        if notes:
            note_entry = {
                'timestamp': datetime.now().isoformat(),
                'phase': phase,
                'notes': notes,
                'actions': actions
            }
            current_notes = project.get('operator_notes', [])
            current_notes.append(note_entry)
            updates['operator_notes'] = current_notes

        # Apply updates
        success = project_manager.update_ci_project(project_id, updates)

        if success:
            # Get updated project
            updated_project = project_manager.get_ci_project(project_id)

            return jsonify({
                'message': f'Successfully updated {phase} phase',
                'project_id': project_id,
                'updated_status': updated_project['status'],
                'pdca_status': updated_project['pdca_cycle'][phase]['status']
            }), 200
        else:
            return jsonify({
                'error': 'Failed to update project'
            }), 500

    except Exception as e:
        return jsonify({
            'error': 'Failed to update CI project',
            'message': str(e)
        }), 500


@app.route('/ci/create', methods=['POST'])
def create_ci_project():
    """
    POST /ci/create - Create a new CI project from OOS case

    Request Body:
    {
        "sample_id": "S1023500",
        "test_name": "Moisture Content"
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'No data provided'
            }), 400

        sample_id = data.get('sample_id')
        test_name = data.get('test_name')

        if not sample_id or not test_name:
            return jsonify({
                'error': 'sample_id and test_name are required'
            }), 400

        # Load manufacturing data
        data_sources = project_manager.load_manufacturing_data()

        # Find the specific OOS case
        lims_results = data_sources['lims_test_results']
        lims_samples = data_sources['lims_samples']

        oos_case = lims_results[
            (lims_results['Sample_ID'] == sample_id) &
            (lims_results['Test_Name'] == test_name) &
            (lims_results['Status'] == 'OOS')
        ]

        if oos_case.empty:
            return jsonify({
                'error': 'OOS case not found',
                'sample_id': sample_id,
                'test_name': test_name
            }), 404

        # Create OOS case dictionary
        oos_case_dict = {
            'sample_id': oos_case.iloc[0]['Sample_ID'],
            'test_name': oos_case.iloc[0]['Test_Name'],
            'test_value': oos_case.iloc[0]['Result_Value'],
            'test_unit': oos_case.iloc[0]['Unit'],
            'min_spec': oos_case.iloc[0]['Min_Spec'],
            'max_spec': oos_case.iloc[0]['Max_Spec'],
            'status': oos_case.iloc[0]['Status'],
            'test_datetime': oos_case.iloc[0]['Test_DateTime'],
            'batch_id': lims_samples[lims_samples['Sample_ID'] == sample_id].iloc[0]['Batch_ID'],
            'product_id': None  # Will be filled by consolidate_related_data
        }

        # Get Product_ID from MES data
        batch_id = oos_case_dict['batch_id']
        mes_batch_records = data_sources['mes_batch_records']
        batch_record = mes_batch_records[mes_batch_records['Batch_ID'] == batch_id]
        oos_case_dict['product_id'] = batch_record['Product_ID'].iloc[0] if not batch_record.empty else None

        # Consolidate data and create project
        consolidated_data = project_manager.consolidate_related_data(
            oos_case_dict, data_sources)
        project_id = project_manager.create_ci_project(consolidated_data)

        # Generate AI analysis
        analysis = ai_engine.generate_ai_analysis(consolidated_data)
        ai_engine.update_ci_project_with_analysis(
            project_manager, project_id, analysis)

        return jsonify({
            'message': 'CI project created successfully',
            'project_id': project_id,
            'oos_case': oos_case_dict
        }), 201

    except Exception as e:
        return jsonify({
            'error': 'Failed to create CI project',
            'message': str(e)
        }), 500


@app.route('/ci/<project_id>/analyze', methods=['POST'])
def regenerate_analysis(project_id):
    """
    POST /ci/{id}/analyze - Regenerate AI analysis for a project
    """
    try:
        project = project_manager.get_ci_project(project_id)
        if not project:
            return jsonify({
                'error': 'Project not found',
                'project_id': project_id
            }), 404

        # Generate new AI analysis
        analysis = ai_engine.generate_ai_analysis(project['consolidated_data'])
        success = ai_engine.update_ci_project_with_analysis(
            project_manager, project_id, analysis)

        if success:
            return jsonify({
                'message': 'AI analysis regenerated successfully',
                'project_id': project_id,
                'analysis': analysis
            }), 200
        else:
            return jsonify({
                'error': 'Failed to regenerate analysis'
            }), 500

    except Exception as e:
        return jsonify({
            'error': 'Failed to regenerate analysis',
            'message': str(e)
        }), 500


if __name__ == '__main__':
    print("🚀 Starting CI API Server...")
    print("📡 Available endpoints:")
    print("  GET  /health - Health check")
    print("  GET  /ci - List all CI projects")
    print("  GET  /ci/{id} - Get project details")
    print("  POST /ci/create - Create new CI project")
    print("  POST /ci/{id}/update - Update project phase")
    print("  POST /ci/{id}/analyze - Regenerate AI analysis")
    print("\n🌐 Server starting on http://localhost:5001")

    app.run(debug=True, host='0.0.0.0', port=5001)
