"""Marshmallow schemas for HR module models.

These schemas replace the naive ``for key in data: setattr(...)`` pattern
with explicit, validated field deserialization.  Every schema includes
``tenant_id`` as a read-only field so that the ORM scoping can enforce
tenant isolation at the API layer.

Uses plain ``marshmallow.Schema`` (like ``modules/uom/api.py``) to avoid
SQLAlchemy model dependency issues since tenant_id columns are added
via migrations in T0.3.
"""

from marshmallow import Schema, fields, validate


# ------------------------------------------------------------------
# Department
# ------------------------------------------------------------------


class DepartmentSchema(Schema):
    """Schema for Department model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    code = fields.Str(required=True, validate=validate.Length(max=20))
    name = fields.Str(required=True)
    parent_id = fields.Int(allow_none=True)
    is_active = fields.Bool()

    class Meta:
        # Whitelisted updatable fields for PUT
        updatable = ("name", "parent_id", "is_active")


department_schema = DepartmentSchema()
departments_schema = DepartmentSchema(many=True)


# ------------------------------------------------------------------
# Employee
# ------------------------------------------------------------------


class EmployeeSchema(Schema):
    """Schema for Employee model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    employee_number = fields.Str(required=True, validate=validate.Length(max=50))
    userId = fields.Int(allow_none=True)
    first_name = fields.Str(required=True)
    last_name = fields.Str(required=True)
    email = fields.Str(allow_none=True)
    phone = fields.Str(allow_none=True)
    department_id = fields.Int(allow_none=True)
    job_title = fields.Str(allow_none=True)
    hire_date = fields.Date(allow_none=True)
    termination_date = fields.Date(allow_none=True)
    status = fields.Str(allow_none=True)
    employee_type = fields.Str(allow_none=True)
    salary = fields.Float(allow_none=True)
    is_active = fields.Bool()

    class Meta:
        # Whitelisted updatable fields for PUT
        updatable = (
            "first_name",
            "last_name",
            "email",
            "phone",
            "department_id",
            "job_title",
            "hire_date",
            "termination_date",
            "status",
            "employee_type",
            "salary",
        )


employee_schema = EmployeeSchema()
employees_schema = EmployeeSchema(many=True)


# ------------------------------------------------------------------
# Attendance
# ------------------------------------------------------------------


class AttendanceSchema(Schema):
    """Schema for Attendance model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    employee_id = fields.Int(required=True)
    date = fields.Date(required=True)
    check_in = fields.Time(allow_none=True)
    check_out = fields.Time(allow_none=True)
    break_duration = fields.Int()
    overtime_hours = fields.Float()
    status = fields.Str(allow_none=True)
    notes = fields.Str(allow_none=True)

    class Meta:
        updatable = ("status", "notes", "check_in", "check_out")


attendance_schema = AttendanceSchema()
attendances_schema = AttendanceSchema(many=True)


# ------------------------------------------------------------------
# LeaveRequest
# ------------------------------------------------------------------


class LeaveRequestSchema(Schema):
    """Schema for LeaveRequest model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    employee_id = fields.Int(required=True)
    leave_type = fields.Str(required=True, validate=validate.OneOf([
        "vacation", "sick", "personal", "maternity", "paternity"
    ]))
    start_date = fields.Date(required=True)
    end_date = fields.Date(required=True)
    days = fields.Float(required=True)
    reason = fields.Str(allow_none=True)
    status = fields.Str()
    approved_by = fields.Int(allow_none=True)
    approved_at = fields.DateTime(allow_none=True)

    class Meta:
        updatable = ("status", "reason", "approved_by", "approved_at")


leave_request_schema = LeaveRequestSchema()
leave_requests_schema = LeaveRequestSchema(many=True)


# ------------------------------------------------------------------
# PayrollPeriod
# ------------------------------------------------------------------


class PayrollPeriodSchema(Schema):
    """Schema for PayrollPeriod model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    code = fields.Str(required=True, validate=validate.Length(max=20))
    name = fields.Str(required=True)
    year = fields.Int(required=True)
    month = fields.Int(required=True)
    start_date = fields.Date(required=True)
    end_date = fields.Date(required=True)
    status = fields.Str()

    class Meta:
        updatable = ("name", "status")


payroll_period_schema = PayrollPeriodSchema()
payroll_periods_schema = PayrollPeriodSchema(many=True)


# ------------------------------------------------------------------
# Payslip
# ------------------------------------------------------------------


class PayslipSchema(Schema):
    """Schema for Payslip model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    employee_id = fields.Int(required=True)
    period_id = fields.Int(required=True)
    payslip_number = fields.Str(required=True, validate=validate.Length(max=50))
    gross_pay = fields.Float()
    deductions = fields.Float()
    net_pay = fields.Float()
    taxes = fields.Float()
    employer_contributions = fields.Float()
    payment_date = fields.Date(allow_none=True)
    status = fields.Str()
    notes = fields.Str(allow_none=True)

    class Meta:
        updatable = (
            "gross_pay",
            "deductions",
            "net_pay",
            "taxes",
            "employer_contributions",
            "payment_date",
            "status",
            "notes",
        )


payslip_schema = PayslipSchema()
payslips_schema = PayslipSchema(many=True)


# ------------------------------------------------------------------
# PayslipLine
# ------------------------------------------------------------------


class PayslipLineSchema(Schema):
    """Schema for PayslipLine model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    payslip_id = fields.Int(required=True)
    description = fields.Str(required=True)
    type = fields.Str(required=True)
    amount = fields.Float()


payslip_line_schema = PayslipLineSchema()
payslip_lines_schema = PayslipLineSchema(many=True)


# ------------------------------------------------------------------
# Course
# ------------------------------------------------------------------


class CourseSchema(Schema):
    """Schema for Course model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    code = fields.Str(required=True, validate=validate.Length(max=50))
    title = fields.Str(required=True)
    description = fields.Str(allow_none=True)
    provider = fields.Str(allow_none=True)
    duration_hours = fields.Float(allow_none=True)
    cost = fields.Float(allow_none=True)
    category = fields.Str(allow_none=True)
    is_mandatory = fields.Bool()
    is_active = fields.Bool()

    class Meta:
        updatable = (
            "title",
            "description",
            "provider",
            "duration_hours",
            "cost",
            "category",
            "is_mandatory",
            "is_active",
        )


course_schema = CourseSchema()
courses_schema = CourseSchema(many=True)


# ------------------------------------------------------------------
# TrainingRecord
# ------------------------------------------------------------------


class TrainingRecordSchema(Schema):
    """Schema for TrainingRecord model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    employee_id = fields.Int(required=True)
    course_id = fields.Int(required=True)
    completion_date = fields.Date(required=True)
    expiry_date = fields.Date(allow_none=True)
    score = fields.Float(allow_none=True)
    result = fields.Str(validate=validate.OneOf(["passed", "failed"]), allow_none=True)
    notes = fields.Str(allow_none=True)


training_record_schema = TrainingRecordSchema()
training_records_schema = TrainingRecordSchema(many=True)


# ------------------------------------------------------------------
# Certification
# ------------------------------------------------------------------


class CertificationSchema(Schema):
    """Schema for Certification model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    employee_id = fields.Int(required=True)
    name = fields.Str(required=True)
    issuer = fields.Str(allow_none=True)
    issue_date = fields.Date(required=True)
    expiry_date = fields.Date(allow_none=True)
    certificate_number = fields.Str(allow_none=True)
    is_active = fields.Bool()

    class Meta:
        updatable = ("name", "issuer", "issue_date", "expiry_date", "certificate_number")


certification_schema = CertificationSchema()
certifications_schema = CertificationSchema(many=True)


# ------------------------------------------------------------------
# Skill
# ------------------------------------------------------------------


class SkillSchema(Schema):
    """Schema for Skill model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    code = fields.Str(required=True, validate=validate.Length(max=50))
    name = fields.Str(required=True)
    category = fields.Str(allow_none=True)
    description = fields.Str(allow_none=True)
    is_active = fields.Bool()


skill_schema = SkillSchema()
skills_schema = SkillSchema(many=True)


# ------------------------------------------------------------------
# SkillMatrix
# ------------------------------------------------------------------


class SkillMatrixSchema(Schema):
    """Schema for SkillMatrix model."""

    id = fields.Int()
    tenant_id = fields.Integer(dump_only=True)
    employee_id = fields.Int(required=True)
    skill_id = fields.Int(required=True)
    level = fields.Int()
    years_experience = fields.Float(allow_none=True)
    is_verified = fields.Bool()
    notes = fields.Str(allow_none=True)


skill_matrix_schema = SkillMatrixSchema()
skill_matrices_schema = SkillMatrixSchema(many=True)