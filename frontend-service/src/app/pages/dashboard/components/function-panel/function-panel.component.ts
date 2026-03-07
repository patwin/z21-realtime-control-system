import { Component, computed, signal, inject } from '@angular/core';
import { toSignal} from '@angular/core/rxjs-interop';

import { ToggleButtonModule } from 'primeng/togglebutton';
import { FormsModule } from '@angular/forms';
import { ButtonModule } from 'primeng/button';
import { TagModule } from 'primeng/tag';
import { ImageModule } from 'primeng/image';
import { DividerModule } from 'primeng/divider';

import { LocoInfo} from '../../../../data/models/loco.model';

import { ControlWebsocketService } from '../../../../core/services/websocket-services/control-websocket.service';
import {TelemetryWebsocketService} from '../../../../core/services/websocket-services/telemetry-websocket.service';

@Component({
  selector: 'app-function-panel',
  imports: [
    ToggleButtonModule,
    FormsModule,
    ButtonModule,
    TagModule,
    ImageModule,
    DividerModule
  ],
  templateUrl: './function-panel.component.html',
  styleUrl: './function-panel.component.css',
})
export class FunctionPanelComponent {
  private wsControl = inject(ControlWebsocketService);
  private wsTelemetry = inject(TelemetryWebsocketService);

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

  telemetryState = toSignal(this.wsTelemetry.data$, {
    initialValue: {
      Type: 'LAN_RAILCOM_DATACHANGED',
      LocoAddress: 3,
      ReceiveCounter: 0,
      ErrorCounter: 0,
      Options: 0,
      Speed: 0,
      QoS: 0,
      Timestamp_Recorded: 0
    }
  });

  isOnline = toSignal(this.wsTelemetry.isOnline$, {
    initialValue: false
  });

  currentStatus = computed<{label: string, severity: "success" | "warn" | "danger"}>(() => {
    if (!this.isOnline()) return {
      label: "OFFLINE",
      severity: "danger",
    };

    if (this.telemetryState().Speed > 0) return {
      label: "FÄHRT",
      severity: "success",
    }

    return {
      label: "STEHT",
      severity: "warn",
    }
  })

  isHonkFunction(key: string): boolean {
    const honkKeys = ["F2", "F3", "F4"];

    return honkKeys.includes(key);
  }


  functionKeys = computed(() => Object.keys(this.locoState().Functions).slice(0,10));

  constructor() {
    this.wsControl.data$.subscribe((data) => {
      this.locoState.set(data);
    })
  }

  toggleLight(isActive: boolean) {
    this.sendFunction("F0", isActive);
  }

  sendFunction(key: string, isActive: boolean) {
    const index = parseInt(key.replace(/\D/g, ""), 10);

    this.wsControl.sendCommand({
      Type: "LAN_X_SET_LOCO_FUNCTION",
      Payload: {
        LocoAddress: this.locoState().LocoAddress,
        FunctionIndex: index,
        SwitchType: isActive ? "on" : "off"
      }
    });
  }

}
