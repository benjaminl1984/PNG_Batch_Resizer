# PNG Batch Resizer

![gui](pngbatch.png)

## Overview
The PNG Batch Resizer is a Python application built with PyQt6 and Pillow, designed to resize all PNG images in a selected folder. The graphical user interface (GUI) allows users to specify a scaling percentage, add a prefix to resized files, and choose whether to keep original files. The application processes images in a separate thread to ensure a responsive UI, with real-time progress updates and detailed logging.

## Features
- **Batch Processing**: Resize all PNG files in a selected folder.
- **Custom Scaling**: Set a scaling percentage (1% to 100%) for resizing images.
- **File Naming**: Add a custom prefix to resized files (default: `scaled_`).
- **Original File Option**: Choose to keep or overwrite original PNG files.
- **Progress Monitoring**: Displays a progress bar and detailed log of processed files, including original and new dimensions.
- **Error Handling**: Logs and reports errors for individual files or general processing issues.
- **Cancel Option**: Stop the resizing process at any time.
- **Responsive GUI**: Uses a separate thread for image processing to keep the interface responsive.
- **Log Management**: View processing details and clear the log as needed.

## Requirements
- **Python**: Version 3.6 or higher.
- **Dependencies**:
  - PyQt6
  - Pillow (PIL)
- Install dependencies using:
  ```bash
  pip install PyQt6 Pillow
  ```

## Installation
1. Clone or download the repository containing `png_batch_resizer_gui.py`.
2. Ensure Python 3.6+ is installed on your system.
3. Install the required dependencies:
   ```bash
   pip install PyQt6 Pillow
   ```
4. Run the application:
   ```bash
   python png_batch_resizer_gui.py
   ```

## Usage
1. **Launch the Application**: Run the script to open the GUI.
2. **Select Folder**: Click "Durchsuchen" to choose a folder containing PNG images.
3. **Configure Settings**:
   - Set the desired scaling percentage using the spin box (default: 25%).
   - Enter a prefix for resized files (default: `scaled_`).
   - Check or uncheck "Originaldateien behalten" to keep or overwrite original files.
4. **Start Processing**: Click "Verarbeitung starten" to begin resizing.
5. **Monitor Progress**: View the progress bar and log for real-time updates on processed files and any errors.
6. **Cancel Processing**: Click "Abbrechen" to stop the process if needed.
7. **Clear Log**: Use the "Log löschen" button to clear the processing log.
8. **Review Results**: A dialog will confirm successful completion or report any errors after processing.

## File Structure
- `png_batch_resizer_gui.py`: The main Python script containing the application logic and GUI.

## Output Specifications
- **Input Files**: Processes `.png` and `.PNG` files in the selected folder.
- **Output Files**:
  - Resized files are saved in the same folder with the specified prefix (if keeping originals) or overwrite the originals (if not keeping).
  - Uses LANCZOS resampling for high-quality resizing.
  - Saved as PNG with optimization enabled.
- **Log Output**: Logs include original and new dimensions for each file, success/failure status, and any errors encountered.

## Notes
- The application only processes PNG files; other image formats are ignored.
- The GUI remains responsive during processing due to the use of a separate `QThread` for image resizing.
- If no PNG files are found in the selected folder, an error message is displayed.
- The log automatically scrolls to the latest entry for easy monitoring.

## Limitations
- Only supports PNG files; other formats (e.g., JPG, BMP) are not processed.
- Scaling is percentage-based; fixed pixel dimensions are not supported.
- No support for advanced image processing (e.g., cropping, color adjustments).

## Future Improvements
- Add support for additional image formats (e.g., JPG, BMP).
- Allow fixed pixel dimensions for resizing.
- Implement batch processing for multiple folders.
- Add options for output format selection (e.g., JPEG, TIFF).
- Include preview functionality for resized images.

## License
This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Contact
For questions or support, please contact the developer at [support@x.ai](mailto:support@x.ai).
