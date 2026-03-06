import { Component, computed, signal, inject } from '@angular/core';
import { ToggleButtonModule } from 'primeng/togglebutton';
import { FormsModule } from '@angular/forms';

import { LocoInfo} from '../../../../data/models/loco.model';
import { ControlWebsocketService } from '../../../../core/services/websocket-services/control-websocket.service';

@Component({
  selector: 'app-function-panel',
  imports: [
    ToggleButtonModule,
    FormsModule
  ],
  templateUrl: './function-panel.component.html',
  styleUrl: './function-panel.component.css',
})
export class FunctionPanelComponent {
  private wsControl = inject(ControlWebsocketService);

  locoState = signal<LocoInfo>({
    Type: "LAN_X_LOCO_INFO",
    LocoAddress: 3,
    Direction: "forward",
    Step: 0,
    Light: false,
    Functions: {
      "F1": false,
      "F2": false,
      "F3": false,
      "F4": false,
      "F5": false,
      "F6": false
    },
    Mode: 128,
    Busy: false,
  });

  functionKeys = computed(() => Object.keys(this.locoState().Functions).slice(0,10));

  constructor() {
    this.wsControl.data$.subscribe((data) => {
      this.locoState.set(data);
    })
  }

}
