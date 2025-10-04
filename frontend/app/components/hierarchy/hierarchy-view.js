import { LitElement, html, css } from '../../vendor/lit/index.js';
import { api } from '../../api.js';
import '../../components/shared/data-grid.js';
import '../../components/shared/spinner.js';
import { store } from '../../store.js';

class TdmsHierarchyView extends LitElement {
  static properties = {
    loading: { type: Boolean },
    error: { type: String },
    selectedGroupId: { type: String },
    selectedProgramId: { type: String },
    selectedSubsystemId: { type: String },
    groups: { type: Array },
    programs: { type: Array },
    subsystems: { type: Array },
    components: { type: Array }
  };

  static styles = css`
    :host {
      display: block;
    }
    .layout {
      display: grid;
      grid-template-columns: 280px 1fr;
      gap: 1.5rem;
    }
    sl-card::part(base) {
      border-radius: var(--tdms-radius);
    }
  `;

  constructor() {
    super();
    this.loading = true;
    this.error = '';
    this.groups = [];
    this.programs = [];
    this.subsystems = [];
    this.components = [];
  }

  connectedCallback() {
    super.connectedCallback();
    this.refresh();
  }

  async refresh() {
    this.loading = true;
    try {
      const groups = await api.get('/hierarchy/groups');
      const programs = await api.get('/hierarchy/programs');
      const subsystems = await api.get('/hierarchy/subsystems');
      const components = await api.get('/hierarchy/components');
      this.groups = groups;
      this.programs = programs;
      this.subsystems = subsystems;
      this.components = components;
      store.update({ groups, programs, subsystems, components });
    } catch (error) {
      this.error = error.message;
      store.pushNotification(`Hierarchy load failed: ${error.message}`, 'error');
    } finally {
      this.loading = false;
    }
  }

  selectGroup(id) {
    this.selectedGroupId = id;
    store.update({ selectedGroup: id });
  }

  selectProgram(id) {
    this.selectedProgramId = id;
    store.update({ selectedProgram: id });
  }

  selectSubsystem(id) {
    this.selectedSubsystemId = id;
  }

  renderTree() {
    return html`
      <sl-card>
        <div slot="header" class="toolbar">
          <h3>Hierarchy</h3>
          <sl-button size="small" variant="default" @click=${() => this.refresh()}>Refresh</sl-button>
        </div>
        ${this.loading
          ? html`<tdms-spinner></tdms-spinner>`
          : html`
              <sl-tree selection="single">
                ${this.groups.map((group) => html`
                  <sl-tree-item
                    expanded
                    ?selected=${group.id === this.selectedGroupId}
                    @click=${() => this.selectGroup(group.id)}
                    >${group.name}
                    ${this.programs
                      .filter((program) => program.group_id === group.id)
                      .map((program) => html`
                        <sl-tree-item
                          expanded
                          ?selected=${program.id === this.selectedProgramId}
                          @click=${(event) => {
                            event.stopPropagation();
                            this.selectGroup(group.id);
                            this.selectProgram(program.id);
                          }}
                          >${program.name}
                          ${this.subsystems
                            .filter((sub) => sub.program_id === program.id)
                            .map((sub) => html`
                              <sl-tree-item
                                expanded
                                ?selected=${sub.id === this.selectedSubsystemId}
                                @click=${(event) => {
                                  event.stopPropagation();
                                  this.selectGroup(group.id);
                                  this.selectProgram(program.id);
                                  this.selectSubsystem(sub.id);
                                }}
                                >${sub.name}
                                ${this.components
                                  .filter((component) => component.subsystem_id === sub.id)
                                  .map((component) => html`
                                    <sl-tree-item>
                                      ${component.name}
                                    </sl-tree-item>
                                  `)}
                              </sl-tree-item>
                            `)}
                        </sl-tree-item>
                      `)}
                  </sl-tree-item>
                `)}
              </sl-tree>
            `}
      </sl-card>
    `;
  }

  renderDetails() {
    const selectedProgram = this.programs.find((p) => p.id === this.selectedProgramId);
    const selectedGroup = this.groups.find((g) => g.id === this.selectedGroupId);
    const selectedSubsystem = this.subsystems.find((s) => s.id === this.selectedSubsystemId);
    const relatedComponents = this.components.filter((c) => !this.selectedSubsystemId || c.subsystem_id === this.selectedSubsystemId);

    return html`
      <sl-card>
        <div slot="header">
          <h3>Details</h3>
        </div>
        ${this.error
          ? html`<sl-alert variant="danger" open>${this.error}</sl-alert>`
          : html`
              <div class="split two">
                <sl-card>
                  <strong>Group</strong>
                  <p>${selectedGroup ? selectedGroup.description || selectedGroup.name : 'Select a group'}</p>
                </sl-card>
                <sl-card>
                  <strong>Program</strong>
                  <p>${selectedProgram ? selectedProgram.description || selectedProgram.name : 'Select a program'}</p>
                </sl-card>
                <sl-card>
                  <strong>Subsystem</strong>
                  <p>${selectedSubsystem ? selectedSubsystem.description || selectedSubsystem.name : 'Select a subsystem'}</p>
                </sl-card>
              </div>
              <h4>Components</h4>
              <tdms-data-grid
                .columns=${[
                  { key: 'name', label: 'Component' },
                  { key: 'description', label: 'Description' },
                  { key: 'created_at', label: 'Created' }
                ]}
                .rows=${relatedComponents}
                emptyLabel="No components defined"
              ></tdms-data-grid>
            `}
      </sl-card>
    `;
  }

  render() {
    return html`
      <div class="layout">
        ${this.renderTree()} ${this.renderDetails()}
      </div>
    `;
  }
}

customElements.define('tdms-hierarchy-view', TdmsHierarchyView);




