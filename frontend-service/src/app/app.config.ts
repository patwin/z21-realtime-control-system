import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { providePrimeNG } from 'primeng/config';

import Lara from '@primeuix/themes/lara'
import {definePreset} from '@primeuix/themes';


const MyPreset = definePreset(Lara, {
  semantic: {
    primary: {
      50: '{orange.50}',
      100: '{orange.100}',
      200: '{orange.200}',
      300: '{orange.300}',
      400: '{orange.400}',
      500: '{orange.500}',
      600: '{orange.600}',
      700: '{orange.700}',
      800: '{orange.800}',
      900: '{orange.900}',
      950: '{orange.950}'
    },
    colorScheme: {
      light: {
        surface: {
          0: '#ffffff',
          50: '{zinc.50}',
          100: '{zinc.100}',
          200: '{zinc.200}',
          300: '{zinc.300}',
          400: '{zinc.400}',
          500: '{zinc.500}',
          600: '{zinc.600}',
          700: '{zinc.700}',
          800: '{zinc.800}',
          900: '{zinc.900}',
          950: '{zinc.950}'
        }
      }
    }
  },

  components: {
    togglebutton: {
      colorScheme: {
        light: {
          root: {
            fontWeight: '700',
            borderColor: '{zinc.400}',
            color: '{zinc.800}',
            hoverColor: '{zinc.800}',
            hoverBackground: '{zinc.400}',
            background: '{zinc.200}',

            checkedBackground: '{primary.400}',
            checkedBorderColor: '{primary.400}',
            checkedColor: '{zinc.800}',
          },
        }
      }
    },
    button: {
      colorScheme: {
        light: {
          root: {
            label: {
              fontWeight: '700',
            },
            primary: {
              background: '{primary.400}',
              borderColor: '{primary.400}',
              color: '{zinc.800}',

              activeBackground: '{primary.400}',
              activeColor: '{zinc.800}',
              activeBorderColor: '{primary.400}',

              hoverBackground: '{primary.400}',
              hoverColor: '{zinc.800}',
            },
            secondary: {
              background: '{zinc.200}',
              borderColor: '{zinc.400}',
              color: '{zinc.800}',

              hoverBackground: '{zinc.400}',
              hoverBorderColor: '{zinc.400}',
              hoverColor: '{zinc.800}',
            }
          }
        }
      }
    },

    slider: {
      track: {
        size: '12px',
        background: '{zinc.200}'
      },
      handle: {
        width: '24px',
        height: '24px',
        borderRadius: '50%'
      }
    }
  }
});

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    providePrimeNG({
      theme: {
        preset: MyPreset,
      }
    }),
  ]
};
