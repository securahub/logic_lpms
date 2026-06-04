/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.LpmsCourseResult = publicWidget.Widget.extend({
    selector: 'form[action="/lpms/apply"]',
    events: {
        'change select[name="course_id"]': '_onCourseChange',
    },

    start: function () {
        this.$resultSelect = this.$('select[name="result_id"]');
        this.allResultOptions = [];
        var self = this;

        // Cache all options on load
        this.$resultSelect.find('option').each(function () {
            var $opt = $(this);
            if ($opt.val()) {
                self.allResultOptions.push({
                    value: $opt.val(),
                    text: $opt.text(),
                    course_id: $opt.data('course-id')
                });
            }
        });

        this._onCourseChange(); // Initialize state
        return this._super.apply(this, arguments);
    },

    _onCourseChange: function () {
        var courseID = this.$('select[name="course_id"]').val();

        // Reset options: keep only the placeholder
        this.$resultSelect.find('option').filter(function () {
            return this.value !== "";
        }).remove();

        if (courseID) {
            var self = this;
            this.allResultOptions.forEach(function (opt) {
                // Loose comparison because val() is string, course_id might be int/string
                if (opt.course_id == courseID) {
                    self.$resultSelect.append($('<option>', {
                        value: opt.value,
                        text: opt.text,
                        'data-course-id': opt.course_id
                    }));
                }
            });
        }
    }
});
