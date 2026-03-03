import {Component, inject} from '@angular/core';
import {toSignal} from '@angular/core/rxjs-interop';

import {WebsocketService} from '../../../../core/services/websocket-service/websocket-service';


@Component({
  selector: 'app-control-panel',
  imports: [],
  templateUrl: './control-panel.html',
  styleUrl: './control-panel.css',
})
export class ControlPanel {
  private ws = inject(WebsocketService)

  telemetryState = toSignal(this.ws.locoTelemetry$, {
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

  locoState = toSignal(this.ws.locoInfo$);
}
