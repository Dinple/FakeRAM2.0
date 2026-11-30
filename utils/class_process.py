################################################################################
# PROCESS CLASS
#
# This class stores the infromation about the process that the memory is being
# generated in. Every memory has a pointer to a process object. The information
# for the process comes from the json configuration file (typically before the
# "sram" list section).
################################################################################
from decimal import Decimal


class Process:

  def __init__(self, json_data):
    self.tech_nm = int(json_data['tech_nm'])
    self.tech_um = self.tech_nm / 1000.0
    self.voltage = str(json_data['voltage'])
    self.metal_prefix = str(json_data['metal_prefix'])
    self.metal_layer = str(json_data['metal_layer'])
    self.column_mux_factor = int(json_data['column_mux_factor'])
    self.interface = json_data.get('interface', 'legacy')
    if self.interface not in ('legacy', 'ariane133'):
      raise ValueError('interface must be legacy or ariane133')

    for key in ('pin_width_nm', 'pin_pitch_nm', 'metal_track_pitch_nm', 'manufacturing_grid_nm',
                'snap_width_nm', 'snap_height_nm'):
      value = Decimal(str(json_data.get(key, 1) if key.startswith('snap_') else json_data[key]))
      if not value.is_finite() or value <= 0:
        raise ValueError(f'{key} must be a positive finite length')
      setattr(self, key, value)
      setattr(self, key.replace('_nm', '_um'), value / 1000)
    self.contacted_poly_pitch_nm = json_data.get('contacted_poly_pitch_nm')
    self.fin_pitch_nm = json_data.get('fin_pitch_nm')
    self.bitcell_width_nm = json_data.get('bitcell_width_nm')
    self.bitcell_height_nm = json_data.get('bitcell_height_nm')

    if self.pin_pitch_nm % self.metal_track_pitch_nm:
      raise ValueError('pin_pitch_nm must be a multiple of metal_track_pitch_nm')
    if self.pin_pitch_nm % self.manufacturing_grid_nm:
      raise ValueError('pin_pitch_nm must be a multiple of manufacturing_grid_nm')
    self.obstruction_layers = json_data.get('obstruction_layers')
    self.pg_rails = None
    if 'pg_rails' in json_data:
      rails = json_data['pg_rails']
      layer = rails['layer']
      width = Decimal(str(rails['width_nm']))
      pitch = Decimal(str(rails['pitch_nm']))
      if not layer or layer == self.metal_layer or not 0 < width < pitch:
        raise ValueError('pg_rails require a separate layer and 0 < width_nm < pitch_nm')
      if (width / 2) % self.manufacturing_grid_nm or pitch % self.manufacturing_grid_nm:
        raise ValueError('pg_rails must align to the manufacturing grid')
      self.pg_rails = (layer, width / 1000, pitch / 1000)
