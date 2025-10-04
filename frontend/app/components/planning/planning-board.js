import { LitElement, html, css } from '../../vendor/lit/index.js';
import { api } from '../../api.js';
import '../shared/data-grid.js';
import '../shared/form-dialog.js';
import '../shared/spinner.js';
import { store } from '../../store.js';

class TdmsPlanningBoard extends LitElement {
  static properties = {
    loading: { type: Boolean },
    phases: { type: Array },
    testPlans: { type: Array },
    measurements: { type: Array },
    showPhaseDialog: { type: Boolean },
    showPlanDialog: { type: Boolean }
  };

  static styles = css`
    :host {
      display: block;
    }
    .grid {
      display: grid;
      gap: 1.5rem;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    }
    sl-card::part(base) {
      border-radius: var(--tdms-radius);
    }
  `;

  constructor() {
    super();
    this.loading = true;
    this.phases = [];
    this.testPlans = [];
    this.measurements = [];
  }

  connectedCallback() {
    super.connectedCallback();
    this.refresh();
  }

  async refresh() {
    this.loading = true;
    try {
      const phases = await api.get('/planning/phases');
      const testPlans = await api.get('/planning/test-plans');
      const measurements = await api.get('/planning/measurement-records');
      this.phases = phases;
      this.testPlans = testPlans;
      this.measurements = measurements;
    } catch (error) {
      store.pushNotification(`Failed to load planning data: ${error.message}`, 'error');
    } finally {
      this.loading = false;
    }
  }

  openPhaseDialog() {
    this.renderRoot.querySelector('#phaseDialog').show();
  }

  openPlanDialog() {
    this.renderRoot.querySelector('#planDialog').show();
  }

  async handlePhaseSubmit(event) {
    const formData = event.detail;
    try {
      await api.post('/planning/phases', {
        ...formData,
        entity_type: formData.entity_type || 'group',
        entity_id: formData.entity_id || 'quick-start'
      });
      store.pushNotification('Phase created', 'success');
      this.refresh();
    } catch (error) {
      store.pushNotification(`Create phase failed: ${error.message}`, 'error');
    }
  }

  async handlePlanSubmit(event) {
    const formData = event.detail;
    try {
      await api.post('/planning/test-plans', formData);
      store.pushNotification('Test plan created', 'success');
      this.refresh();
    } catch (error) {
      store.pushNotification(`Create test plan failed: ${error.message}`, 'error');
    }
  }

  renderPhaseCard() {
    return html`
      <sl-card>
        <div slot="header" class="toolbar">
          <h3>Phases</h3>
          <sl-button size="small" variant="primary" @click=${() => this.openPhaseDialog()}>New Phase</sl-button>
        </div>
        ${this.loading
          ? html`<tdms-spinner></tdms-spinner>`
          : html`
              <tdms-data-grid
                .columns=${[
                  { key: 'name', label: 'Name' },
                  { key: 'status', label: 'Status' },
                  { key: 'start_date', label: 'Start' },
                  { key: 'end_date', label: 'End' }
                ]}
                .rows=${this.phases}
                emptyLabel="Create your first phase to begin planning"
              ></tdms-data-grid>
            `}
      </sl-card>
    `;
  }

  renderTestPlans() {
    const enrichedPlans = this.testPlans.map((plan) => ({
      ...plan,
      anomaly_count: this.measurements.filter((m) => m.test_plan_id === plan.id && m.anomaly_flag).length
    }));
    return html`
      <sl-card>
        <div slot="header" class="toolbar">
          <h3>Test Plans</h3>
          <sl-button size="small" variant="primary" @click=${() => this.openPlanDialog()}>New Test Plan</sl-button>
        </div>
        ${this.loading
          ? html`<tdms-spinner></tdms-spinner>`
          : html`
              <tdms-data-grid
                .columns=${[
                  { key: 'name', label: 'Name' },
                  { key: 'status', label: 'Status' },
                  {
                    key: 'anomaly_count',
                    label: 'Anomalies',
                    render: (row) =>
                      row.anomaly_count
                        ? html`<span class="badge">${row.anomaly_count} flagged</span>`
                        : '—'
                  }
                ]}
                .rows=${enrichedPlans}
                emptyLabel="No test plans defined"
              ></tdms-data-grid>
            `}
      </sl-card>
    `;
  }

  renderMeasurements() {
    return html`
      <sl-card>
        <div slot="header">
          <h3>Recent Measurements</h3>
        </div>
        ${this.loading
          ? html`<tdms-spinner></tdms-spinner>`
          : html`
              <tdms-data-grid
                .columns=${[
                  { key: 'value', label: 'Value' },
                  { key: 'units', label: 'Units' },
                  { key: 'measured_at', label: 'Measured At' },
                  {
                    key: 'anomaly_flag',
                    label: 'Status',
                    render: (row) => (row.anomaly_flag ? html`<span class="badge">Anomaly</span>` : 'Normal')
                  }
                ]}
                .rows=${this.measurements.slice(0, 8)}
                emptyLabel="No measurements ingested yet"
              ></tdms-data-grid>
            `}
      </sl-card>
    `;
  }

  renderForms() {
    return html`
      <tdms-form-dialog
        id="phaseDialog"
        label="Create Phase"
        submitLabel="Create"
        @tdms-submit=${(event) => this.handlePhaseSubmit(event)}
      >
        <sl-input name="name" label="Name" required></sl-input>
        <sl-select
          name="status"
          label="Status"
          value="draft"
          help-text="Set to active to make it the current execution phase"
        >
          <sl-menu-item value="draft">Draft</sl-menu-item>
          <sl-menu-item value="active">Active</sl-menu-item>
          <sl-menu-item value="complete">Complete</sl-menu-item>
        </sl-select>
        <sl-input name="entity_type" label="Entity Type" value="group"></sl-input>
        <sl-input name="entity_id" label="Entity ID" value="default"></sl-input>
      </tdms-form-dialog>

      <tdms-form-dialog
        id="planDialog"
        label="Create Test Plan"
        submitLabel="Create"
        @tdms-submit=${(event) => this.handlePlanSubmit(event)}
      >
        <sl-input name="name" label="Name" required></sl-input>
        <sl-select name="status" label="Status" value="draft">
          <sl-menu-item value="draft">Draft</sl-menu-item>
          <sl-menu-item value="scheduled">Scheduled</sl-menu-item>
          <sl-menu-item value="running">Running</sl-menu-item>
          <sl-menu-item value="complete">Complete</sl-menu-item>
        </sl-select>
        <sl-select name="phase_id" label="Phase" required>
          ${this.phases.map((phase) => html`<sl-menu-item value="${phase.id}">${phase.name}</sl-menu-item>`)}
        </sl-select>
      </tdms-form-dialog>
    `;
  }

  render() {
    return html`
      ${this.renderForms()}
      <div class="grid">
        ${this.renderPhaseCard()} ${this.renderTestPlans()} ${this.renderMeasurements()}
      </div>
    `;
  }
}

customElements.define('tdms-planning-board', TdmsPlanningBoard);




