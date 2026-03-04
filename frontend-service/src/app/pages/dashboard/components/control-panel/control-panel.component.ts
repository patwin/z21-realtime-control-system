import {Component, inject, signal, computed} from '@angular/core';
import {toSignal} from '@angular/core/rxjs-interop';

import {SelectButtonModule} from 'primeng/selectbutton';
import {SliderModule} from 'primeng/slider';
import {FormsModule} from '@angular/forms';

import {TelemetryWebsocketService} from '../../../../core/services/websocket-services/telemetry-websocket.service';
import {ControlWebsocketService} from '../../../../core/services/websocket-services/control-websocket.service';
import {LocoInfo} from '../../../../data/models/loco.model';



@Component({
  selector: 'app-control-panel',
  imports: [
    SelectButtonModule,
    SliderModule,
    FormsModule],
  templateUrl: './control-panel.component.html',
  styleUrl: './control-panel.component.css',
})
export class ControlPanelComponent {
  private wsTelemetry = inject(TelemetryWebsocketService)
  private wsControl = inject(ControlWebsocketService)

  telemetryState = toSignal(this.wsTelemetry.data$, {
    initialValue: {
      Type: "LAN_RAILCOM_DATACHANGED",
      LocoAddress: 3,
      ReceiveCounter: 0,
      ErrorCounter: 0,
      Options: 0,
      Speed: 0,
      QoS: 0
    } as any
  });

  locoState = signal<LocoInfo>({
    Type: 'LAN_X_LOCO_INFO',
    LocoAddress: 3,
    Direction: 'forward',
    Step: 0,
    Light: false,
    Functions: {},
    Mode: 128,
    Busy: false,
  });

  directionOptions = [
    { label: "RÜCKWÄRTS", value: "backward" },
    { label: "HALT", value: "stop" },
    { label: "VORWÄRTS", value: "forward" }
  ]


  constructor() {
    this.wsControl.data$.subscribe((data) => {
      console.log("Control-Panel hat Daten empfangen: ", data);
      this.locoState.set(data);
    });
  }


  currentDirection = computed(() => {
    const step = this.locoState().Step;
    const direction = this.locoState().Direction;

    if (step === 0)
      return "stop";

    return direction;
  });

}
