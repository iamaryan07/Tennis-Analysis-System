def convert_pixel_to_meter(pixel_distance, reference_height_in_pixel, reference_height_in_meter):
    return (pixel_distance*reference_height_in_meter)/reference_height_in_pixel

def convert_meter_to_pixel(meter_distance, reference_height_in_pixel, reference_height_in_meter):
    return (meter_distance*reference_height_in_pixel)/reference_height_in_meter