# backend/app/crud.py
from sqlalchemy.orm import Session
from typing import List, Optional
from . import models, schemas

# =====================================================
# 1. Hierarchy: Groups, Programs, Subsystems, Components
# =====================================================

def create_group(db: Session, item: schemas.GroupCreate) -> models.Group:
    g = models.Group(**item.dict())
    db.add(g)
    db.commit()
    db.refresh(g)
    return g

def get_group(db: Session, group_id: int) -> Optional[models.Group]:
    return db.query(models.Group).filter(models.Group.id == group_id).first()

def list_groups(db: Session) -> List[models.Group]:
    return db.query(models.Group).all()


def create_program(db: Session, item: schemas.ProgramCreate) -> models.Program:
    p = models.Program(**item.dict())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

def get_program(db: Session, program_id: int) -> Optional[models.Program]:
    return db.query(models.Program).filter(models.Program.id == program_id).first()

def list_programs(db: Session, group_id: Optional[int] = None) -> List[models.Program]:
    q = db.query(models.Program)
    if group_id:
        q = q.filter(models.Program.group_id == group_id)
    return q.all()


def create_subsystem(db: Session, item: schemas.SubsystemCreate) -> models.Subsystem:
    s = models.Subsystem(**item.dict())
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

def get_subsystem(db: Session, subsystem_id: int) -> Optional[models.Subsystem]:
    return db.query(models.Subsystem).filter(models.Subsystem.id == subsystem_id).first()

def list_subsystems(db: Session, program_id: Optional[int] = None) -> List[models.Subsystem]:
    q = db.query(models.Subsystem)
    if program_id:
        q = q.filter(models.Subsystem.program_id == program_id)
    return q.all()


def create_component(db: Session, item: schemas.ComponentCreate) -> models.Component:
    c = models.Component(**item.dict())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

def get_component(db: Session, component_id: int) -> Optional[models.Component]:
    return db.query(models.Component).filter(models.Component.id == component_id).first()

def list_components(db: Session, subsystem_id: Optional[int] = None) -> List[models.Component]:
    q = db.query(models.Component)
    if subsystem_id:
        q = q.filter(models.Component.subsystem_id == subsystem_id)
    return q.all()

# =====================================================
# 2. Phases & Test Plans
# =====================================================

def create_phase(db: Session, item: schemas.PhaseCreate) -> models.Phase:
    p = models.Phase(**item.dict())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

def get_phase(db: Session, phase_id: int) -> Optional[models.Phase]:
    return db.query(models.Phase).filter(models.Phase.id == phase_id).first()

def list_phases(db: Session, scope: Optional[str] = None, scope_id: Optional[int] = None) -> List[models.Phase]:
    q = db.query(models.Phase)
    if scope and scope_id:
        q = q.filter(models.Phase.owner_type == scope, models.Phase.owner_id == scope_id)
    return q.all()


def create_testplan(db: Session, item: schemas.TestPlanCreate) -> models.TestPlan:
    t = models.TestPlan(**item.dict())
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

def get_testplan(db: Session, testplan_id: int) -> Optional[models.TestPlan]:
    return db.query(models.TestPlan).filter(models.TestPlan.id == testplan_id).first()

def list_testplans(db: Session, phase_id: Optional[int] = None) -> List[models.TestPlan]:
    q = db.query(models.TestPlan)
    if phase_id:
        q = q.filter(models.TestPlan.phase_id == phase_id)
    return q.all()

# =====================================================
# 3. Devices & Allocations
# =====================================================

def create_device(db: Session, item: schemas.DeviceCreate) -> models.Device:
    d = models.Device(**item.dict())
    db.add(d)
    db.commit()
    db.refresh(d)
    return d

def get_device(db: Session, device_id: int) -> Optional[models.Device]:
    return db.query(models.Device).filter(models.Device.id == device_id).first()

def list_devices(db: Session) -> List[models.Device]:
    return db.query(models.Device).all()


def create_allocation(db: Session, item: schemas.AllocationCreate) -> models.Allocation:
    a = models.Allocation(**item.dict())
    db.add(a)
    db.commit()
    db.refresh(a)
    return a

def list_allocations(db: Session, test_plan_id: Optional[int] = None) -> List[models.Allocation]:
    q = db.query(models.Allocation)
    if test_plan_id:
        q = q.filter(models.Allocation.test_plan_id == test_plan_id)
    return q.all()

# =====================================================
# 4. Measurement Definitions & Templates
# =====================================================

def create_measurement_def(db: Session, item: schemas.MeasurementDefCreate) -> models.MeasurementDef:
    m = models.MeasurementDef(**item.dict())
    db.add(m)
    db.commit()
    db.refresh(m)
    return m

def get_measurement_def(db: Session, mid: int) -> Optional[models.MeasurementDef]:
    return db.query(models.MeasurementDef).filter(models.MeasurementDef.id == mid).first()

def list_measurement_defs(db: Session, scope: Optional[str] = None, scope_id: Optional[int] = None) -> List[models.MeasurementDef]:
    q = db.query(models.MeasurementDef)
    if scope and scope_id:
        q = q.filter(models.MeasurementDef.scope == scope, models.MeasurementDef.scope_id == scope_id)
    return q.all()


def create_template(db: Session, item: schemas.TemplateCreate) -> models.Template:
    t = models.Template(**item.dict())
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

def get_template(db: Session, tid: int) -> Optional[models.Template]:
    return db.query(models.Template).filter(models.Template.id == tid).first()

def list_templates(db: Session) -> List[models.Template]:
    return db.query(models.Template).all()

# =====================================================
# 5. Accel Bindings
# =====================================================

def create_accel_binding(db: Session, item: schemas.AccelBindingScope) -> models.AccelBinding:
    a = models.AccelBinding(**item.dict())
    db.add(a)
    db.commit()
    db.refresh(a)
    return a

def list_accel_bindings(db: Session, scope: Optional[str] = None, scope_id: Optional[int] = None) -> List[models.AccelBinding]:
    q = db.query(models.AccelBinding)
    if scope and scope_id:
        q = q.filter(models.AccelBinding.scope == scope, models.AccelBinding.scope_id == scope_id)
    return q.all()

# =====================================================
# 6. Usage Models, Variables, Empirical Data
# =====================================================

def create_usage_model(db: Session, item: schemas.UsageModelCreate) -> models.UsageModel:
    u = models.UsageModel(**item.dict())
    db.add(u)
    db.commit()
    db.refresh(u)
    return u

def list_usage_models(db: Session) -> List[models.UsageModel]:
    return db.query(models.UsageModel).all()


def create_usage_variable(db: Session, item: schemas.UsageVariableCreate) -> models.UsageVariable:
    v = models.UsageVariable(**item.dict())
    db.add(v)
    db.commit()
    db.refresh(v)
    return v


def create_usage_empirical(db: Session, item: schemas.UsageEmpiricalCreate) -> models.UsageEmpirical:
    e = models.UsageEmpirical(**item.dict())
    db.add(e)
    db.commit()
    db.refresh(e)
    return e

# =====================================================
# 7. Reliability Fits & RBD
# =====================================================

def create_reliability_fit(db: Session, item: schemas.ReliabilityFitCreate) -> models.ReliabilityFit:
    r = models.ReliabilityFit(**item.dict())
    db.add(r)
    db.commit()
    db.refresh(r)
    return r

def list_reliability_fits(db: Session, scope: Optional[str] = None, scope_id: Optional[int] = None) -> List[models.ReliabilityFit]:
    q = db.query(models.ReliabilityFit)
    if scope and scope_id:
        q = q.filter(models.ReliabilityFit.scope == scope, models.ReliabilityFit.scope_id == scope_id)
    return q.all()


def create_rbd_node(db: Session, item: schemas.RBDNodeCreate) -> models.RBDNode:
    n = models.RBDNode(**item.dict())
    db.add(n)
    db.commit()
    db.refresh(n)
    return n

def create_rbd_link(db: Session, item: schemas.RBDLinkCreate) -> models.RBDLink:
    l = models.RBDLink(**item.dict())
    db.add(l)
    db.commit()
    db.refresh(l)
    return l
