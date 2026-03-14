# Project & Client Management System
# Structure: Projects -> Buildings -> Analyses -> Reports

from typing import Dict, List, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from bson import ObjectId


# ============================================================================
# DATA MODELS
# ============================================================================

class ClientInfo(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    address: Optional[str] = None
    notes: Optional[str] = None


class ProjectCreate(BaseModel):
    name: str
    client: Optional[ClientInfo] = None
    description: Optional[str] = None
    project_type: str = "residential"  # residential, commercial, mixed
    status: str = "active"  # active, completed, on_hold, archived
    tags: Optional[List[str]] = []


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    client: Optional[ClientInfo] = None
    description: Optional[str] = None
    project_type: Optional[str] = None
    status: Optional[str] = None
    tags: Optional[List[str]] = None


class AnalysisRecord(BaseModel):
    analysis_type: str  # thermal, thermal_bridge, moisture, risk, scenario, strategy
    analysis_id: str
    created_at: str
    summary: Optional[Dict[str, Any]] = None


class ReportRecord(BaseModel):
    report_id: str
    report_type: str  # client_report, technical_report, summary
    created_at: str
    filename: str
    file_url: Optional[str] = None


# ============================================================================
# PROJECT MANAGEMENT FUNCTIONS
# ============================================================================

async def create_project(db, user_id: str, project_data: ProjectCreate) -> Dict[str, Any]:
    """Create a new project"""
    project = {
        "user_id": user_id,
        "name": project_data.name,
        "client": project_data.client.dict() if project_data.client else None,
        "description": project_data.description,
        "project_type": project_data.project_type,
        "status": project_data.status,
        "tags": project_data.tags or [],
        "buildings": [],  # List of building IDs
        "analyses": [],   # List of analysis records
        "reports": [],    # List of report records
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    result = await db.projects.insert_one(project)
    project["id"] = str(result.inserted_id)
    del project["_id"] if "_id" in project else None
    
    return project


async def get_projects(db, user_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get all projects for a user"""
    query = {"user_id": user_id}
    if status:
        query["status"] = status
    
    projects = []
    cursor = db.projects.find(query).sort("updated_at", -1)
    
    async for project in cursor:
        project["id"] = str(project["_id"])
        del project["_id"]
        
        # Count buildings and analyses
        project["building_count"] = len(project.get("buildings", []))
        project["analysis_count"] = len(project.get("analyses", []))
        project["report_count"] = len(project.get("reports", []))
        
        projects.append(project)
    
    return projects


async def get_project(db, user_id: str, project_id: str) -> Optional[Dict[str, Any]]:
    """Get a single project with full details"""
    try:
        project = await db.projects.find_one({
            "_id": ObjectId(project_id),
            "user_id": user_id
        })
        
        if project:
            project["id"] = str(project["_id"])
            del project["_id"]
            
            # Fetch associated buildings
            buildings = []
            for building_id in project.get("buildings", []):
                building = await db.buildings.find_one({"_id": ObjectId(building_id)})
                if building:
                    building["id"] = str(building["_id"])
                    del building["_id"]
                    buildings.append(building)
            
            project["buildings_data"] = buildings
            
        return project
    except Exception:
        return None


async def update_project(db, user_id: str, project_id: str, update_data: ProjectUpdate) -> Optional[Dict[str, Any]]:
    """Update a project"""
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}
    update_dict["updated_at"] = datetime.utcnow().isoformat()
    
    if update_data.client:
        update_dict["client"] = update_data.client.dict()
    
    result = await db.projects.update_one(
        {"_id": ObjectId(project_id), "user_id": user_id},
        {"$set": update_dict}
    )
    
    if result.modified_count > 0:
        return await get_project(db, user_id, project_id)
    return None


async def delete_project(db, user_id: str, project_id: str) -> bool:
    """Delete a project (archives it)"""
    result = await db.projects.update_one(
        {"_id": ObjectId(project_id), "user_id": user_id},
        {"$set": {"status": "archived", "updated_at": datetime.utcnow().isoformat()}}
    )
    return result.modified_count > 0


async def add_building_to_project(db, user_id: str, project_id: str, building_id: str) -> bool:
    """Associate a building with a project"""
    result = await db.projects.update_one(
        {"_id": ObjectId(project_id), "user_id": user_id},
        {
            "$addToSet": {"buildings": building_id},
            "$set": {"updated_at": datetime.utcnow().isoformat()}
        }
    )
    return result.modified_count > 0


async def remove_building_from_project(db, user_id: str, project_id: str, building_id: str) -> bool:
    """Remove a building from a project"""
    result = await db.projects.update_one(
        {"_id": ObjectId(project_id), "user_id": user_id},
        {
            "$pull": {"buildings": building_id},
            "$set": {"updated_at": datetime.utcnow().isoformat()}
        }
    )
    return result.modified_count > 0


async def add_analysis_to_project(
    db, user_id: str, project_id: str, 
    analysis_type: str, analysis_id: str, summary: Optional[Dict] = None
) -> bool:
    """Record an analysis for a project"""
    analysis_record = {
        "analysis_type": analysis_type,
        "analysis_id": analysis_id,
        "created_at": datetime.utcnow().isoformat(),
        "summary": summary
    }
    
    result = await db.projects.update_one(
        {"_id": ObjectId(project_id), "user_id": user_id},
        {
            "$push": {"analyses": analysis_record},
            "$set": {"updated_at": datetime.utcnow().isoformat()}
        }
    )
    return result.modified_count > 0


async def add_report_to_project(
    db, user_id: str, project_id: str,
    report_type: str, filename: str, file_url: Optional[str] = None
) -> str:
    """Record a generated report for a project"""
    report_id = f"RPT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    
    report_record = {
        "report_id": report_id,
        "report_type": report_type,
        "created_at": datetime.utcnow().isoformat(),
        "filename": filename,
        "file_url": file_url
    }
    
    await db.projects.update_one(
        {"_id": ObjectId(project_id), "user_id": user_id},
        {
            "$push": {"reports": report_record},
            "$set": {"updated_at": datetime.utcnow().isoformat()}
        }
    )
    
    return report_id


# ============================================================================
# PORTFOLIO ANALYTICS
# ============================================================================

async def get_portfolio_analytics(db, user_id: str) -> Dict[str, Any]:
    """Get portfolio-level analytics for a consultant"""
    
    # Count projects by status
    pipeline = [
        {"$match": {"user_id": user_id}},
        {"$group": {
            "_id": "$status",
            "count": {"$sum": 1}
        }}
    ]
    
    status_counts = {}
    async for doc in db.projects.aggregate(pipeline):
        status_counts[doc["_id"]] = doc["count"]
    
    # Count total buildings
    total_buildings = await db.buildings.count_documents({"user_id": user_id})
    
    # Count analyzed buildings
    analyzed_buildings = await db.buildings.count_documents({
        "user_id": user_id,
        "analysis_results": {"$exists": True}
    })
    
    # Get recent activity
    recent_projects = []
    cursor = db.projects.find({"user_id": user_id}).sort("updated_at", -1).limit(5)
    async for project in cursor:
        recent_projects.append({
            "id": str(project["_id"]),
            "name": project["name"],
            "status": project["status"],
            "updated_at": project["updated_at"]
        })
    
    # Calculate average building score
    avg_score_pipeline = [
        {"$match": {"user_id": user_id, "analysis_results.overall_score": {"$exists": True}}},
        {"$group": {
            "_id": None,
            "avg_score": {"$avg": "$analysis_results.overall_score"}
        }}
    ]
    
    avg_score = 0
    async for doc in db.buildings.aggregate(avg_score_pipeline):
        avg_score = round(doc.get("avg_score", 0), 1)
    
    return {
        "summary": {
            "total_projects": sum(status_counts.values()),
            "active_projects": status_counts.get("active", 0),
            "completed_projects": status_counts.get("completed", 0),
            "total_buildings": total_buildings,
            "analyzed_buildings": analyzed_buildings,
            "average_building_score": avg_score
        },
        "projects_by_status": status_counts,
        "recent_activity": recent_projects,
        "completion_rate": round(analyzed_buildings / max(total_buildings, 1) * 100, 1)
    }


# ============================================================================
# CLIENT MANAGEMENT
# ============================================================================

async def get_clients(db, user_id: str) -> List[Dict[str, Any]]:
    """Get unique clients from all projects"""
    pipeline = [
        {"$match": {"user_id": user_id, "client": {"$ne": None}}},
        {"$group": {
            "_id": "$client.email",
            "name": {"$first": "$client.name"},
            "email": {"$first": "$client.email"},
            "company": {"$first": "$client.company"},
            "project_count": {"$sum": 1},
            "projects": {"$push": {"id": {"$toString": "$_id"}, "name": "$name"}}
        }},
        {"$sort": {"name": 1}}
    ]
    
    clients = []
    async for doc in db.projects.aggregate(pipeline):
        clients.append({
            "name": doc.get("name", "Unknown"),
            "email": doc.get("email"),
            "company": doc.get("company"),
            "project_count": doc["project_count"],
            "projects": doc["projects"][:5]  # Limit to 5 recent projects
        })
    
    return clients
