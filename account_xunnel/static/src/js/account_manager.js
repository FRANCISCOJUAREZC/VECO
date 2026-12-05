/** @odoo-module **/
// Copyright 2026 Morwi Encoders Consulting SA de CV
// License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).
// Odoo 19 port of the legacy "tag.xunnel.add.account.manager" client action:
// loads the Xunnel/Paybook SyncWidget and opens it to add bank credentials.

import { Component, onWillStart, useState } from "@odoo/owl";
import { loadCSS, loadJS } from "@web/core/assets";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class XunnelAccountManager extends Component {
    static template = "account_xunnel.AccountManager";
    static props = ["*"];

    setup() {
        this.orm = useService("orm");
        this.state = useState({ ready: false });
        onWillStart(async () => {
            this.info = await this.orm.call("res.users", "get_xunnel_token", []);
            await Promise.all([loadCSS(this.info.css), loadJS(this.info.src)]);
            this.state.ready = true;
        });
    }

    openManager() {
        const widget = new window.SyncWidget({
            token: this.info.token,
            element: ".o_xunnel_widget_container",
            config: { locale: this.info.locale, navigation: { quickAnswer: true } },
        });
        widget.$on("closed", () => window.location.reload());
        widget.$on("status", (...args) => console.warn(...args));
        widget.open();
    }
}

registry.category("actions").add("tag.xunnel.add.account.manager", XunnelAccountManager);
