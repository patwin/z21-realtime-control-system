import { Component } from '@angular/core';

import {ControlPanelComponent} from './components/control-panel/control-panel.component';
import {FunctionPanelComponent} from './components/function-panel/function-panel.component';
import {TelemetryPanelComponent} from './components/telemetry-panel/telemetry-panel.component';

@Component({
  selector: 'app-dashboard',
  imports: [
    ControlPanelComponent,
    FunctionPanelComponent,
    TelemetryPanelComponent
  ],
  templateUrl: './dashboard.component.html',
  styleUrl: './dashboard.component.css',
})
export class DashboardComponent {

}
