/** @odoo-module **/

import { Component, useState, onMounted, useEffect } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class NursingDashboard extends Component {
    setup() {
        this.orm = useService("orm");
        this.action = useService("action");

        this.state = useState({
            activePage: "dashboard",
        });

        // 🔥 Run AFTER DOM is rendered when page changes
        useEffect(
            () => {
                if (this.state.activePage === "schedule") {
                    this.renderCalendar();
                }
            },
            () => [this.state.activePage]
        );
    }

    showPage(page) {
        this.state.activePage = page;
    }

    async renderCalendar() {
        const calendarEl = document.getElementById("calendar");
        if (!calendarEl) return;

        // Avoid multiple calendar instances
        if (this.calendar) {
            this.calendar.destroy();
        }

        const records = await this.orm.searchRead(
            "nurse.schedule",
            [],
            ["name", "start_date", "end_date"]
        );

        this.calendar = new FullCalendar.Calendar(calendarEl, {
            initialView: "dayGridMonth",
            height: "auto",
            fixedWeekCount: false,
            headerToolbar: false,

            events: records.map(r => ({
                title: r.name,
                start: r.start_date,
                end: r.end_date,
            })),
        });

        this.calendar.render();
    }

    openAddPopup() {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "nurse.schedule",
            views: [[false, "form"]],
            target: "new",
            onClose: () => {
                if (this.calendar) {
                    this.calendar.refetchEvents();
                }
            },
        });
    }
    openAddUser() {
        this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Add New User',
            res_model: 'res.users',
            view_mode: 'kanban,list,form',
            views: [[false, 'kanban'], [false, 'list'], [false, 'form']],
            target: 'current',
            context: {
                form_view_ref: 'base.view_users_form',
            }
        });
    }

    openELearning() {
        this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Elearning',
            res_model: 'slide.channel',
            views: [[false, 'kanban'],[false,'list'],[false,'form']],
            target: 'current',
        });
    }
    openCalendar() {
        this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Schedule',
            res_model: 'calendar.event',
            views: [[false, 'calendar'],[false,'list'],[false,'form']],
            target: 'current',
        });
    }
}

NursingDashboard.template = "NursingDashboard";
registry.category("actions").add("nursing_dashboard", NursingDashboard);
