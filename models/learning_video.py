from odoo import models, fields, api

class LpmsLearningVideo(models.Model):
    _name = 'lpms.learning.video'
    _description = 'LPMS Learning Video'
    _order = 'create_date desc'

    title = fields.Char(string='Title', required=True)
    video_url = fields.Char(string='Video URL', help="Paste the YouTube URL or Embed URL here")
    embed_code = fields.Text(string='Embed Code', compute='_compute_embed_code', store=True, readonly=False)
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)

    @api.depends('video_url')
    def _compute_embed_code(self):
        for record in self:
            if record.video_url:
                # Simple logic to convert YouTube watch URLs to embed URLs
                if 'youtube.com/watch?v=' in record.video_url:
                    video_id = record.video_url.split('v=')[1].split('&')[0]
                    record.embed_code = f'<iframe width="100%" height="315" src="https://www.youtube.com/embed/{video_id}" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>'
                elif 'youtu.be/' in record.video_url:
                    video_id = record.video_url.split('youtu.be/')[1].split('?')[0]
                    record.embed_code = f'<iframe width="100%" height="315" src="https://www.youtube.com/embed/{video_id}" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>'
                else:
                    # Fallback or keep existing if manually edited
                    if not record.embed_code:
                         record.embed_code = f'<p>Video URL: <a href="{record.video_url}" target="_blank">{record.video_url}</a></p>'
            elif not record.embed_code:
                record.embed_code = False
