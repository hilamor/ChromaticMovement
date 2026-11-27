# Chromatic Movement - RGB design tool
# Simulates how a full-colour (RGB) image recorded into a strain-responsive structurally-coloured
# material changes colour and shape as the material is stretched.
#
# Requires Pillow, NumPy and Colour (colour-science) libraries: pip install -r requirements.txt
# Three input parameters of image filename, number of frames in animation, and tilt angle of the projector in degrees
# e.g. in terminal or command line run 'python rgbsim.py filename.jpg 20 0'
import sys, math, os
import numpy
from PIL import Image
import colour
from colour import MSDS_CMFS, SDS_ILLUMINANTS
from colour.models import RGB_COLOURSPACE_sRGB

# Check for number of input arguments
if len(sys.argv) < 4:
    print("Please input three parameters of image filename, number of desired frames in output animation, and tilt angle of the projector in degrees")
    print("e.g. python rgbsim.py filename.jpg 20 0")
    sys.exit(1)

# Strain calculation parameters
strain_start = 1
strain_final = 2
frame_count = int(sys.argv[2])
if frame_count < 2:
    print("Number of frames must be at least 2")
    sys.exit(1)

# Fabrication parameters
projector_tilt_angle_deg = float(sys.argv[3])

# Values to be calculated later
max_value = 0

# Image importing
inputfilename = sys.argv[1]
print ("Importing",inputfilename,"...")
# Convert to RGB so greyscale, palette and RGBA (e.g. PNG with transparency) inputs also work
inputimage = Image.open(inputfilename).convert("RGB")

# Get input image resolution and set output image resolution (with 10 pixel white buffer on all sides)
input_x_res = inputimage.width
input_y_res = inputimage.height
output_x_res = int(input_x_res * strain_final) + 10
output_y_res = input_y_res + 10

# Create array of blank images to store each frame
images = [Image.new("RGB",(output_x_res,output_y_res),(255,255,255)) for i in range(frame_count)]

# Start frame loop to create image sequence
print("Calculating simulation ...")
for i in range(frame_count):
    print("Frame",i + 1,"/",frame_count,"...")
    # Calculate incremental strain value for each loop
    strain_increment = strain_start + (i * (strain_final - strain_start) / (frame_count - 1))

    # Calculate central wavelengths for each reflection peak
    wavelength_scalefactor = 1 / math.sqrt(strain_increment)
    red_wavelength = 630 * wavelength_scalefactor * (1 / math.cos(projector_tilt_angle_deg * 0.01745))
    green_wavelength = 532 * wavelength_scalefactor * (1 / math.cos(projector_tilt_angle_deg * 0.01745))
    blue_wavelength = 440 * wavelength_scalefactor * (1 / math.cos(projector_tilt_angle_deg * 0.01745))

    # Create synthetic gaussian reflectance peaks based around central wavelengths
    spectral_width = 15
    red_spectrum = colour.colorimetry.sd_gaussian(red_wavelength, spectral_width, method="FWHM")
    green_spectrum = colour.colorimetry.sd_gaussian(green_wavelength, spectral_width, method="FWHM")
    blue_spectrum = colour.colorimetry.sd_gaussian(blue_wavelength, spectral_width, method="FWHM")

    # Calculate CIE XYZ values
    color_matching_functions = MSDS_CMFS["CIE 1931 2 Degree Standard Observer"]
    illuminant = SDS_ILLUMINANTS["D65"]
    red_xyz = colour.sd_to_XYZ(red_spectrum,color_matching_functions,illuminant)
    green_xyz = colour.sd_to_XYZ(green_spectrum,color_matching_functions,illuminant)
    blue_xyz = colour.sd_to_XYZ(blue_spectrum,color_matching_functions,illuminant)

    # Convert XYZ to RGB and HSV (clip values to 0-1 range, will fall outside because narrow spectra are purer colors than 1931 allows)
    red_rgb = numpy.clip(colour.XYZ_to_RGB(red_xyz / 100,RGB_COLOURSPACE_sRGB),0,1)
    green_rgb = numpy.clip(colour.XYZ_to_RGB(green_xyz / 100,RGB_COLOURSPACE_sRGB),0,1)
    blue_rgb = numpy.clip(colour.XYZ_to_RGB(blue_xyz / 100,RGB_COLOURSPACE_sRGB),0,1)
    red_hsv = colour.RGB_to_HSV(red_rgb)
    green_hsv = colour.RGB_to_HSV(green_rgb)
    blue_hsv = colour.RGB_to_HSV(blue_rgb)
    
    # Calculate brightness adjustment on first iteration to account for sensitivity of observing sensor
    # (narrow spectra are inherently dimmer compared to a broadband light source)
    # (TODO this will run into issues with highly tilted projection angles)
    if (i == 0):
        max_value = max(red_hsv[2],green_hsv[2],blue_hsv[2])
        # Use 0.9 instead of 1 to give some buffer
        value_scalefactor = 0.9 / max_value

    # Apply brightness adjustment (again clip to 0-1 range)
    red_hsv[2] = min(red_hsv[2] * value_scalefactor,1)
    green_hsv[2] = min(green_hsv[2] * value_scalefactor,1)
    blue_hsv[2] = min(blue_hsv[2] * value_scalefactor,1)

    # Convert back to RGB and convert from 0-1 to 0-255
    red_rgb = colour.HSV_to_RGB(red_hsv) * 255
    green_rgb = colour.HSV_to_RGB(green_hsv) * 255
    blue_rgb = colour.HSV_to_RGB(blue_hsv) * 255

    # Create output image holder
    outputimage = inputimage.copy()

    # Loop through each pixel in the input image
    for j in range(input_x_res):
        for k in range(input_y_res):
            current_pixel = inputimage.getpixel([j,k])
            # For each input image pixel add R + G + B, if larger than 255 then scale down so it adds to 255
            # This is a limitation of how the photonic structures are recorded within the material
            pixel_total = sum(current_pixel)
            if pixel_total > 255:
                pixel_scalefactor = 255 / pixel_total
                current_pixel = (int(current_pixel[0] * pixel_scalefactor) , int(current_pixel[1] * pixel_scalefactor) , int(current_pixel[2] * pixel_scalefactor))
            # Convert each pixel from 0-255 to 0-1
            ranged_pixel = (current_pixel[0] / 255,current_pixel[1] / 255,current_pixel[2] / 255)
            # Calculate relative contributions to the final color from the three different photonic structures
            red_contribution = red_rgb * ranged_pixel[0]
            green_contribution = green_rgb * ranged_pixel[1]
            blue_contribution = blue_rgb * ranged_pixel[2]
            # Sum up for final color
            final_color_float = red_contribution + green_contribution + blue_contribution
            final_color = (int(final_color_float[0]) , int(final_color_float[1]) , int(final_color_float[2]))
            outputimage.putpixel([j,k],final_color)

    # Rescale image to correspond to stretched material
    scaledoutputimg = outputimage.resize((int(input_x_res * strain_increment) , int(input_y_res / math.sqrt(strain_increment))))

    # Paste scaled image into array
    images[i].paste(scaledoutputimg,(int(output_x_res/2 - scaledoutputimg.width/2) , int(output_y_res/2 - scaledoutputimg.height/2)))

# Export simulated gif
print("Exporting animation ...")
outputfilename = os.path.splitext(inputfilename)[0] + "_animated.gif"
images[0].save(outputfilename,save_all=True,append_images=images[1:],duration=100,loop=0,)
print("Completed:",outputfilename)