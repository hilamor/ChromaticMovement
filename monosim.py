# Chromatic Movement - Greyscale (monochrome) design tool
# Simulates how a greyscale image recorded into a strain-responsive structurally-coloured material,
# with grey level mapped to reflected wavelength, changes colour and shape as the material is stretched.
#
# Requires Pillow, NumPy and Colour (colour-science) libraries: pip install -r requirements.txt
# Four input parameters of image filename, number of frames in animation, and low and high wavelength range in nanometers
# e.g. in terminal or command line run 'python monosim.py filename.jpg 20 450 750'
import sys, math, os
import numpy
from PIL import Image
import colour
from colour import MSDS_CMFS, SDS_ILLUMINANTS
from colour.models import RGB_COLOURSPACE_sRGB

# Check for number of input arguments
if len(sys.argv) < 5:
    print("Please input four parameters of image filename, number of desired frames in output animation, and low and high wavelength values")
    print("e.g. python monosim.py filename.jpg 20 450 750")
    sys.exit(1)

# Black cutoff parameter (tune to remove blue banding)
black_threshold = 10

# Strain calculation parameters
strain_start = 1
strain_final = 2
frame_count = int(sys.argv[2])
if frame_count < 2:
    print("Number of frames must be at least 2")
    sys.exit(1)

# Fabrication parameters
wavelength_low = float(sys.argv[3])
wavelength_high = float(sys.argv[4])

# Values to be calculated later
max_value = 0

# Image importing
inputfilename = sys.argv[1]
print ("Importing",inputfilename,"...")
inputimage = Image.open(inputfilename)

# Get input image resolution and set output image resolution (with 10 pixel white buffer on all sides)
input_x_res = inputimage.width
input_y_res = inputimage.height
output_x_res = int(input_x_res * strain_final) + 10
output_y_res = input_y_res + 10

# Convert image to 8-bit greyscale just to make sure it is greyscale
greyinputimage = inputimage.convert("L")

# Create 255 image masks
masks = []
for i in range(255):
    if i < black_threshold:
        masks.append(greyinputimage.point(lambda k: False))
    else:
        masks.append(greyinputimage.point(lambda k: (k == i) and 255))

# Create array of blank images to store each frame
images = [Image.new("RGB",(output_x_res,output_y_res),(255,255,255)) for i in range(frame_count)]

print("Calculating simulation ...")
for i in range(frame_count):
    print("Frame",i + 1,"/",frame_count,"...")

    # Calculate incremental strain value for each loop
    strain_increment = strain_start + (i * (strain_final - strain_start) / (frame_count - 1))
    wavelength_scalefactor = 1 / math.sqrt(strain_increment)

    # Create holding image
    outputimage = Image.new("RGB",(input_x_res,input_y_res),(0,0,0))

    # Calculate color for each region
    for j in range(255):
        # Calculate center wavelength
        current_wavelength = (wavelength_low + (j * (wavelength_high - wavelength_low) / 254)) * wavelength_scalefactor

        # Create synthetic gaussian reflectance peak based around central wavelengths
        spectral_width = 15
        current_spectrum = colour.colorimetry.sd_gaussian(current_wavelength, spectral_width, method="FWHM")

        # Calculate CIE XYZ values
        color_matching_functions = MSDS_CMFS["CIE 1931 2 Degree Standard Observer"]
        illuminant = SDS_ILLUMINANTS["D65"]
        current_xyz = colour.sd_to_XYZ(current_spectrum,color_matching_functions,illuminant)

        # Convert XYZ to RGB (clip values to 0-1 range, will fall outside because narrow spectra are purer colors than 1931 allows)
        current_rgb = numpy.clip(colour.XYZ_to_RGB(current_xyz / 100,RGB_COLOURSPACE_sRGB),0,1) * 255 * 2
        current_rgb_int_tuple = (int(current_rgb[0]) , int(current_rgb[1]) , int(current_rgb[2]))

        # Paste calculated color to corresponding masked region of the image
        outputimage.paste(current_rgb_int_tuple,masks[j])

    # Rescale image to correspond to stretched material
    scaledoutputimg = outputimage.resize((int(input_x_res * strain_increment) , int(input_y_res / math.sqrt(strain_increment))))

    # Paste scaled image into array
    images[i].paste(scaledoutputimg,(int(output_x_res/2 - scaledoutputimg.width/2) , int(output_y_res/2 - scaledoutputimg.height/2)))

# Export simulated gif
print("Exporting animation ...")
outputfilename = os.path.splitext(inputfilename)[0] + "_animated.gif"
images[0].save(outputfilename,save_all=True,append_images=images[1:],duration=100,loop=0,)
print("Completed:",outputfilename)