import {Component, inject} from '@angular/core';
import {toSignal} from '@angular/core/rxjs-interop';

import {TelemetryWebsocketService} from '../../../../core/services/websocket-services/telemetry-websocket.service';
import {ControlWebsocketService} from '../../../../core/services/websocket-services/control-websocket.service';


@Component({
  selector: 'app-control-panel',
  imports: [],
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

  locoState = toSignal(this.wsControl.data$ );
}
