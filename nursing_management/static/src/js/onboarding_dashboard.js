import { Component, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";

export class OnboardingDashboard extends Component {
    setup() {
        this.state = useState({ active_tab: 'welcome' });
    }

    set_tab(tab) {
        this.state.active_tab = tab;
    }
}

OnboardingDashboard.template = "onboarding_management.OnboardingDashboard";
registry.category("actions").add("onboarding_dashboard", OnboardingDashboard);
