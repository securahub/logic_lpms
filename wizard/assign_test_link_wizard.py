from odoo import models, fields, api

class AssignTestLinkWizard(models.TransientModel):
    _name = 'lpms.assign.test.link.wizard'
    _description = 'Assign Placement Test Link'

    test_link = fields.Char(string='Test Link URL', required=True)
    
    def action_assign_link(self):
        active_ids = self.env.context.get('active_ids', [])
        applications = self.env['lpms.access.application'].browse(active_ids)
        applications.write({'placement_test_link': self.test_link})
        return {'type': 'ir.actions.act_window_close'}
