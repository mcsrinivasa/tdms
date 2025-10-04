import { LitElement, html, css } from '../../vendor/lit/index.js';
import { api } from '../../api.js';
import '../shared/data-grid.js';
import '../shared/spinner.js';
import { store } from '../../store.js';

class TdmsAnalyticsBoard extends LitElement {
  static properties = {
    executing: { type: Boolean },
    rows: { type: Array },
    metrics: { type: Object },
    definition: { type: Object }
  };

  static styles = css`
    :host {
      display: block;
    }
    form {
      display: grid;
      gap: 1rem;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      margin-bottom: 1.5rem;
    }
    sl-card::part(base) {
      border-radius: var(--tdms-radius);
    }
  `;

  constructor() {
    super();
    this.executing = false;
    this.rows = [];
    this.metrics = {};
    this.definition = { filters: {}, metrics: ['count', 'mean', 'std'] };
  }

  async execute(event) {
    event.preventDefault();
    const form = event.target;
    const filters = {};
    if (form.phase_id.value) filters.phase_id = form.phase_id.value;
    if (form.test_plan_id.value) filters.test_plan_id = form.test_plan_id.value;
    if (form.measurement_definition_id.value) filters.measurement_definition_id = form.measurement_definition_id.value;

    const metrics = Array.from(form.querySelectorAll('sl-checkbox[name="metric"]:checked')).map((checkbox) => checkbox.value);

    this.executing = true;
    try {
      const response = await api.post('/analytics/execute', { filters, metrics, visualizations: [] });
      this.rows = response.rows || [];
      this.metrics = response.metrics || {};
      this.definition = { filters, metrics };
      store.pushNotification('Analytics query executed', 'success');
    } catch (error) {
      store.pushNotification(`Analytics failed: ${error.message}`, 'error');
    } finally {
      this.executing = false;
    }
  }

  renderMetrics() {
    if (!Object.keys(this.metrics).length) {
      return html`<p>No metrics yet.</p>`;
    }
    return html`
      <div class="split three">
        ${Object.entries(this.metrics).map(([key, value]) => html`
          <sl-card>
            <strong>${key.toUpperCase()}</strong>
            <p>${typeof value === 'number' ? value.toFixed(3) : value}</p>
          </sl-card>
        `)}
      </div>
    `;
  }

  render() {
    return html`
      <sl-card>
        <div slot="header"><h3>Analytics Query</h3></div>
        <form @submit=${(event) => this.execute(event)}>
          <sl-input label="Phase ID" name="phase_id" placeholder="Optional"></sl-input>
          <sl-input label="Test Plan ID" name="test_plan_id" placeholder="Optional"></sl-input>
          <sl-input label="Measurement Definition ID" name="measurement_definition_id" placeholder="Optional"></sl-input>
          <div style="grid-column:1/-1;">
            <label>Metrics</label>
            <div style="display:flex; gap:1rem;">
              ${['count', 'mean', 'std', 'min', 'max'].map((metric) => html`
                <sl-checkbox name="metric" value="${metric}" ?checked=${this.definition.metrics.includes(metric)}>${metric}</sl-checkbox>
              `)}
            </div>
          </div>
          <div style="grid-column:1/-1; display:flex; justify-content:flex-end; gap:0.5rem;">
            <sl-button variant="primary" type="submit" ?disabled=${this.executing}>
              ${this.executing ? html`<tdms-spinner></tdms-spinner>` : 'Run Query'}
            </sl-button>
          </div>
        </form>
        ${this.renderMetrics()}
        <sl-divider></sl-divider>
        <tdms-data-grid
          .columns=${[
            { key: 'measurement_record_id', label: 'Record' },
            { key: 'test_plan_id', label: 'Test Plan' },
            { key: 'measurement_definition_id', label: 'Measurement' },
            { key: 'value', label: 'Value' },
            { key: 'measured_at', label: 'Measured At' }
          ]}
          .rows=${this.rows}
          emptyLabel="Execute a query to see measurement rows"
        ></tdms-data-grid>
      </sl-card>
    `;
  }
}

customElements.define('tdms-analytics-board', TdmsAnalyticsBoard);




