import { LitElement, html, css } from '../../vendor/lit/index.js';
import { api } from '../../api.js';
import '../shared/data-grid.js';
import '../shared/form-dialog.js';
import '../shared/spinner.js';
import { store } from '../../store.js';

class TdmsUsageModels extends LitElement {
  static properties = {
    loading: { type: Boolean },
    models: { type: Array },
    selectedModelId: { type: String },
    variables: { type: Array },
    profiles: { type: Array }
  };

  static styles = css`
    :host {
      display: block;
    }
    .layout {
      display: grid;
      gap: 1.5rem;
      grid-template-columns: minmax(260px, 320px) 1fr;
    }
    sl-card::part(base) {
      border-radius: var(--tdms-radius);
    }
  `;

  constructor() {
    super();
    this.loading = true;
    this.models = [];
    this.variables = [];
    this.profiles = [];
  }

  connectedCallback() {
    super.connectedCallback();
    this.refresh();
  }

  async refresh() {
    this.loading = true;
    try {
      this.models = await api.get('/usage/models');
      if (this.models.length) {
        await this.loadModelDetail(this.models[0].id);
      }
    } catch (error) {
      store.pushNotification(`Usage models failed to load: ${error.message}`, 'error');
    } finally {
      this.loading = false;
    }
  }

  async loadModelDetail(modelId) {
    this.selectedModelId = modelId;
    try {
      const model = await api.get(`/usage/models/${modelId}`);
      this.variables = model.variables || [];
      const profiles = await api.get('/usage/profiles');
      this.profiles = profiles?.filter?.((profile) => profile.usage_model_id === modelId) ?? [];
    } catch (error) {
      store.pushNotification(`Usage model detail failed: ${error.message}`, 'error');
    }
  }

  openModelDialog() {
    this.renderRoot.querySelector('#modelDialog').show();
  }

  openVariableDialog() {
    this.renderRoot.querySelector('#variableDialog').show();
  }

  async handleModelSubmit(event) {
    try {
      await api.post('/usage/models', event.detail);
      store.pushNotification('Usage model created', 'success');
      this.refresh();
    } catch (error) {
      store.pushNotification(`Create usage model failed: ${error.message}`, 'error');
    }
  }

  async handleVariableSubmit(event) {
    if (!this.selectedModelId) {
      store.pushNotification('Select a usage model first', 'error');
      return;
    }
    let parameters = undefined;
    if (event.detail.parameters) {
      try {
        parameters = JSON.parse(event.detail.parameters);
      } catch (error) {
        store.pushNotification('Parameters must be valid JSON', 'error');
        return;
      }
    }
    try {
      await api.post(`/usage/models/${this.selectedModelId}/vars`, {
        ...event.detail,
        usage_model_id: this.selectedModelId,
        parameters
      });
      store.pushNotification('Usage variable created', 'success');
      this.loadModelDetail(this.selectedModelId);
    } catch (error) {
      store.pushNotification(`Create variable failed: ${error.message}`, 'error');
    }
  }

  renderModels() {
    return html`
      <sl-card>
        <div slot="header" class="toolbar">
          <h3>Usage Models</h3>
          <sl-button variant="primary" size="small" @click=${() => this.openModelDialog()}>New</sl-button>
        </div>
        ${this.loading
          ? html`<tdms-spinner></tdms-spinner>`
          : html`
              <sl-menu>
                ${this.models.map((model) => html`
                  <sl-menu-item
                    ?checked=${model.id === this.selectedModelId}
                    @click=${() => this.loadModelDetail(model.id)}
                  >${model.name}</sl-menu-item>
                `)}
              </sl-menu>
            `}
      </sl-card>
    `;
  }

  renderDetail() {
    const model = this.models.find((m) => m.id === this.selectedModelId);
    if (!model) {
      return html`<sl-card>Select a usage model to review variables and bindings.</sl-card>`;
    }
    return html`
      <sl-card>
        <div slot="header" class="toolbar">
          <div>
            <h3>${model.name}</h3>
            <p class="muted">${model.description || 'No description provided.'}</p>
          </div>
          <sl-button size="small" variant="default" @click=${() => this.openVariableDialog()}>Add Variable</sl-button>
        </div>
        <tdms-data-grid
          .columns=${[
            { key: 'name', label: 'Variable' },
            { key: 'kind', label: 'Kind' },
            { key: 'distribution', label: 'Distribution' },
            {
              key: 'parameters',
              label: 'Parameters',
              render: (row) => Object.entries(row.parameters || {})
                .map(([key, value]) => `${key}: ${value}`)
                .join(', ') || '—'
            }
          ]}
          .rows=${this.variables}
          emptyLabel="Define variables for this usage model"
        ></tdms-data-grid>
        <sl-divider></sl-divider>
        <h4>Profiles</h4>
        <tdms-data-grid
          .columns=${[
            { key: 'scope_type', label: 'Scope' },
            { key: 'scope_id', label: 'Scope ID' }
          ]}
          .rows=${this.profiles}
          emptyLabel="No profiles bound to this usage model"
        ></tdms-data-grid>
      </sl-card>
    `;
  }

  renderDialogs() {
    return html`
      <tdms-form-dialog
        id="modelDialog"
        label="Create Usage Model"
        submitLabel="Create"
        @tdms-submit=${(event) => this.handleModelSubmit(event)}
      >
        <sl-input name="name" label="Name" required></sl-input>
        <sl-textarea name="description" label="Description"></sl-textarea>
      </tdms-form-dialog>
      <tdms-form-dialog
        id="variableDialog"
        label="Create Usage Variable"
        submitLabel="Create"
        @tdms-submit=${(event) => this.handleVariableSubmit(event)}
      >
        <sl-input name="name" label="Name" required></sl-input>
        <sl-select name="kind" label="Kind" value="parametric" required>
          <sl-menu-item value="parametric">Parametric</sl-menu-item>
          <sl-menu-item value="empirical">Empirical</sl-menu-item>
        </sl-select>
        <sl-select name="distribution" label="Distribution" value="normal">
          <sl-menu-item value="normal">Normal</sl-menu-item>
          <sl-menu-item value="lognormal">Lognormal</sl-menu-item>
          <sl-menu-item value="gamma">Gamma</sl-menu-item>
          <sl-menu-item value="weibull">Weibull</sl-menu-item>
          <sl-menu-item value="exponential">Exponential</sl-menu-item>
        </sl-select>
        <sl-textarea
          name="parameters"
          label="Parameters (JSON)"
          help-text='Example: {"mean": 30, "std": 5}'
        ></sl-textarea>
      </tdms-form-dialog>
    `;
  }

  render() {
    return html`
      ${this.renderDialogs()}
      <div class="layout">
        ${this.renderModels()} ${this.renderDetail()}
      </div>
    `;
  }
}

customElements.define('tdms-usage-models', TdmsUsageModels);




