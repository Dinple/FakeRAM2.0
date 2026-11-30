from decimal import Decimal

def get_macro_dimensions(process, sram_data):
  column_mux_factor       = process.column_mux_factor
  width_in_bits           = int(sram_data['width'])
  depth                   = int(sram_data['depth'])
  num_banks               = int(sram_data['banks'])

  # Corresponds to the recommended 122 cell in asap7
  bitcell_height = bitcell_pitch_um(process.bitcell_height_nm, process.fin_pitch_nm, 10)
  bitcell_width = bitcell_pitch_um(process.bitcell_width_nm, process.contacted_poly_pitch_nm, 2)

  all_bitcell_height =  bitcell_height * depth
  all_bitcell_width =  bitcell_width * width_in_bits

  if num_banks == 2 or num_banks == 4:
    all_bitcell_height = all_bitcell_height / num_banks
    all_bitcell_width = all_bitcell_width * num_banks
  elif num_banks != 1:
    raise Exception("Unsupported number of banks: {}".format(num_banks))

  all_bitcell_height = all_bitcell_height / column_mux_factor
  all_bitcell_width = all_bitcell_width * column_mux_factor

  total_height = all_bitcell_height * Decimal('1.2')
  total_width = all_bitcell_width * Decimal('1.2')

  return total_height, total_width


def bitcell_pitch_um(explicit, pitch, scale):
  if explicit is None and pitch is None:
    raise ValueError('Provide a bitcell dimension or its process pitch')
  length = Decimal(str(explicit)) if explicit is not None else Decimal(str(pitch)) * scale
  if not length.is_finite() or length <= 0:
    raise ValueError('Bitcell dimensions must be positive and finite')
  return length / 1000
