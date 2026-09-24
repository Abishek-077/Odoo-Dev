from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

VISIT_STATES=[("draft","Draft"),("confirmed","Confirmed"),("done","Done")]

class ClinicVisit(models.Model):
    _name="clinic.visit"
    _description="Clinic Visit"
    _order="visit_date desc, id desc"
    name=fields.Char(string="Visit Reference",required=True,default="New Visit")
    patient_name=fields.Char(string="Patient Name",required=True)
    doctor_name=fields.Char(string="Doctor Name")
    visit_date=fields.Datetime(string="Visit Date",default=fields.Datetime.now)
    symptoms=fields.Text(string="Symptoms")
    fee=fields.Float(string="Consultation Fee")
    state=fields.Selection(VISIT_STATES,string="Status",default="draft",required=True)  # pyright: ignore[reportArgumentType]
    notes=fields.Text(string="Doctor Notes")

    @api.constrains("fee")
    def _check_fee_non_negative(self):
        for record in self:
            if record.fee<0: raise ValidationError("Consultation fee cannot be negative.")

    def action_confirm(self):
        for record in self:
            if record.state!="draft": raise UserError("Only draft visits can be confirmed.")
            if not record.patient_name: raise UserError("Patient name is required.")
            record.state="confirmed"

    def action_done(self):
        for record in self:
            if record.state!="confirmed": raise UserError("Only confirmed visits can be marked as done.")
            record.state="done"
