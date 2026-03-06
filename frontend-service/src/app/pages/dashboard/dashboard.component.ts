import { Component } from '@angular/core';

import {ControlPanelComponent} from './components/control-panel/control-panel.component';
import {FunctionPanelComponent} from './components/function-panel/function-panel.component';

@Component({
  selector: 'app-dashboard',
  imports: [
    ControlPanelComponent,
    FunctionPanelComponent
  ],
  templateUrl: './dashboard.component.html',
  styleUrl: './dashboard.component.css',
})
export class DashboardComponent {

}
