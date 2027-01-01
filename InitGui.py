# *************************************************************************
# *                                                                       *
# * Copyright (c) 2019-2024 Hakan Seven, Geolta, Paul Ebbers              *
# *                                                                       *
# * This program is free software; you can redistribute it and/or modify  *
# * it under the terms of the GNU Lesser General Public License (LGPL)    *
# * as published by the Free Software Foundation; either version 3 of     *
# * the License, or (at your option) any later version.                   *
# * for detail see the LICENCE text file.                                 *
# *                                                                       *
# * This program is distributed in the hope that it will be useful,       *
# * but WITHOUT ANY WARRANTY; without even the implied warranty of        *
# * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the         *
# * GNU Library General Public License for more details.                  *
# *                                                                       *
# * You should have received a copy of the GNU Library General Public     *
# * License along with this program; if not, write to the Free Software   *
# * Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  *
# * USA                                                                   *
# *                                                                       *
# *************************************************************************
import os
import FreeCAD as App
import FreeCADGui as Gui
import FCBinding
import Parameters_Ribbon
from Parameters_Ribbon import Parameters
from Parameters_Ribbon import Settings
import Standard_Functions_Ribbon as StandardFunctions
import shutil
import sys
from datetime import datetime
import json
import traceback

from PySide.QtCore import Qt, QTimer, QSize, QSettings
from PySide.QtGui import QGuiApplication
from PySide.QtWidgets import (
    QMainWindow,
    QLabel,
    QSizePolicy,
    QApplication,
    QToolButton,
    QStyle,
    QDockWidget,
)

# Set a value for the current needed version of the Ribbon structure. 
# Increasing this, results in a new created default structure file.
CurrentStructureVersion = 2

def QT_TRANSLATE_NOOP(context, text):
    return text


def restoreRibbonStructure(LayoutName = "Default"):
    import Standard_Functions_Ribbon as StandardFunctions
    import Parameters_Ribbon
    from Parameters_Ribbon import Parameters
    import json

    ConfigDirectory = Parameters.CONFIG_DIR
    pathLayouts = os.path.join(os.path.dirname(Parameters_Ribbon.__file__), "Resources", "Layouts")
    
    # Clear the disabled workbenches
    preferences = App.ParamGet("User parameter:BaseApp/Preferences/Workbenches/")
    preferences.SetString("Disabled", "")
    
    # Define a dict to temporaly store the new layout
    Dict = {}

    # Set the layout
    #
    # Write the layout to the parameters
    Parameters_Ribbon.Settings.SetStringSetting("Layout", LayoutName)
    # Get the directory with the files for the default layout
    LayoutDir = os.path.join(pathLayouts, LayoutName)
    if os.path.exists(LayoutDir) is False:
        LayoutDir = os.path.join(ConfigDirectory, "UserLayouts", LayoutName)
    if os.path.exists(LayoutDir) is False:
        if Parameters.DEBUG_MODE is True: 
            StandardFunctions.Print(f"Ribbon UI: Layout {LayoutName} does not exists!", 'Warning')
        return  
    
    SettingsFile = {}
    with open(os.path.join(LayoutDir, "Preferences.json"), "r") as file:
        SettingsFile = json.load(file)
        for key, value in SettingsFile.items():
            if key == "Link_IconSizes":
                Parameters.LINK_ICON_SIZES = value
            if key == "IconSize_Small":
                Parameters.ICON_SIZE_SMALL = value
            if key == "IconSize_Medium":
                Parameters.ICON_SIZE_MEDIUM = value
            if key == "IconSize_Large":
                Parameters.ICON_SIZE_LARGE = value
            if key == "ShowIconText_Small":
                Parameters.SHOW_ICON_TEXT_SMALL = value
            if key == "ShowIconText_Medium":
                Parameters.SHOW_ICON_TEXT_MEDIUM = value
            if key == "ShowIconText_Large":
                Parameters.SHOW_ICON_TEXT_LARGE = value
            if key == "FontSize_Menus":
                Parameters.FONTSIZE_MENUS = value
            if key == "FontSize_Buttons":
                Parameters.FONTSIZE_BUTTONS = value
            if key == "FontSize_Tabs":
                Parameters.FONTSIZE_TABS = value
            if key == "FontSize_Panels":
                Parameters.ICON_SIZE_LARGE = value

            if type(value) is int:
                Parameters_Ribbon.Settings.SetIntSetting(key, value)
            if type(value) is bool:
                Parameters_Ribbon.Settings.SetBoolSetting(key, value)

    # Go through the directory         
    for root, dirs, files in os.walk(LayoutDir):
        for filename in files:            
            if filename != "Preferences.json":
                loadedDict = {}
                # Open the file and store its contents in the dict
                with open(os.path.join(LayoutDir, filename), "r") as file:
                    try:            
                        loadedDict = json.load(file)
                        
                        if "general" not in filename.lower():
                            # Get the workbench name and add it to the Workbench dict
                            WorkBenchName = filename.replace(".json", "")                            
                            if "workbenches" in loadedDict and WorkBenchName in loadedDict["workbenches"]:
                                StandardFunctions.add_keys_nested_dict(Dict, ["workbenches", WorkBenchName], endEmpty=True)
                                Dict["workbenches"][WorkBenchName] = loadedDict["workbenches"][WorkBenchName]
                            if "customToolbars" in loadedDict:
                                StandardFunctions.add_keys_nested_dict(Dict, ["customToolbars", WorkBenchName], endEmpty=True)
                                Dict["customToolbars"][WorkBenchName].update(loadedDict["customToolbars"][WorkBenchName])
                            if "newPanels" in loadedDict and WorkBenchName in loadedDict["newPanels"]:
                                StandardFunctions.add_keys_nested_dict(Dict, ["newPanels"], endEmpty=True)
                                Dict["newPanels"].update(loadedDict["newPanels"])
                            if "dropdownButtons" in loadedDict:
                                StandardFunctions.add_keys_nested_dict(Dict, ["dropdownButtons"], endEmpty=True)
                                Dict["dropdownButtons"].update(loadedDict["dropdownButtons"])
                        if "general" in filename.lower():      
                            # Add the list with ignored toolbars
                            if "ignoredToolbars" in loadedDict:
                                StandardFunctions.add_keys_nested_dict(Dict, ["ignoredToolbars"], endEmpty=True)
                                Dict["ignoredToolbars"] = loadedDict["ignoredToolbars"]
                            # Add the list with icon only toolbars
                            if "iconOnlyToolbars" in loadedDict:
                                StandardFunctions.add_keys_nested_dict(Dict, ["iconOnlyToolbars"], endEmpty=True)
                                Dict["iconOnlyToolbars"] = loadedDict["iconOnlyToolbars"]
                            # Add the list with ignoredToolbars
                            if "ignoredWorkbenches" in loadedDict:
                                StandardFunctions.add_keys_nested_dict(Dict, ["ignoredWorkbenches"], endEmpty=True)
                                Dict["ignoredWorkbenches"] = loadedDict["ignoredWorkbenches"]
                            # Add the list with the quickaccess commands
                            if "quickAccessCommands" in loadedDict:
                                StandardFunctions.add_keys_nested_dict(Dict, ["quickAccessCommands"], endEmpty=True)
                                Dict["quickAccessCommands"] = loadedDict["quickAccessCommands"]
                            if "newPanels" in loadedDict:
                                StandardFunctions.add_keys_nested_dict(Dict, ["newPanels"], endEmpty=True)
                                Dict["newPanels"].update(loadedDict["newPanels"])
                            # Add the dict with the tabgroups
                            if "tabGroups" in loadedDict:                                
                                StandardFunctions.add_keys_nested_dict(Dict, ["tabGroups"], endEmpty=True)
                                Dict["tabGroups"] = loadedDict["tabGroups"]
                    except:
                        if Parameters.DEBUG_MODE is True: 
                            StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')

    # get the path for the Json file
    JsonFile = Parameters.RIBBON_STRUCTURE_JSON
    # Writing to sample.json
    with open(JsonFile, "w") as outfile:
        StandardFunctions.Print(f"Ribbon UI: The ribbon layout was corrupted or deleted and is restored with last used layout named '{LayoutName}'", "Warning")
        json.dump(Dict, outfile, indent=4)
    return True

# Get the resources
ConfigDirectory = Parameters.CONFIG_DIR
pathIcons = Parameters.ICON_LOCATION
pathStylSheets = Parameters.STYLESHEET_LOCATION
pathUI = Parameters.UI_LOCATION
pathScripts = os.path.join(ConfigDirectory, "Scripts")
pathPackages = os.path.join(os.path.dirname(FCBinding.__file__), "Resources", "packages")
pathLayouts = os.path.join(os.path.dirname(FCBinding.__file__), "Resources", "Layouts")
pathBackup = Parameters.BACKUP_LOCATION
sys.path.append(ConfigDirectory)
sys.path.append(pathIcons)
sys.path.append(pathStylSheets)
sys.path.append(pathUI)
sys.path.append(pathPackages)
sys.path.append(pathLayouts)
sys.path.append(pathBackup)

translate = App.Qt.translate
mw: QMainWindow = Gui.getMainWindow()

# Set the wait cursor
QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)

# Move the data files to the new location for fixing issue with the new addon manager
# Function to move the data files out the addon folder to fix issue with the new addon manager
#
#Create the new folder for the data
if not os.path.exists(ConfigDirectory):
    os.makedirs(ConfigDirectory)
    
# Move the files if present
if Settings.GetStringSetting("RibbonStructure") == os.path.join(os.path.dirname(FCBinding.__file__), "RibbonStructure.json"):
    try:
        # Update the paths for the ribbon structure and the backup folder
        Settings.SetStringSetting("RibbonStructure", os.path.join(ConfigDirectory, "RibbonStructure.json"))
        # Copy the data files if they exits
        if os.path.exists(os.path.join(os.path.dirname(FCBinding.__file__), "RibbonStructure.json")): 
            shutil.copyfile(os.path.join(os.path.dirname(FCBinding.__file__), "RibbonStructure.json"), os.path.join(ConfigDirectory, "RibbonStructure.json"))
        if os.path.exists(os.path.join(os.path.dirname(FCBinding.__file__), "RibbonDataFile.dat")):
            shutil.copyfile(os.path.join(os.path.dirname(FCBinding.__file__), "RibbonDataFile.dat"), os.path.join(ConfigDirectory, "RibbonDataFile.dat"))
        if os.path.exists(os.path.join(os.path.dirname(FCBinding.__file__), "RibbonDataFile2.dat")):
            shutil.copyfile(os.path.join(os.path.dirname(FCBinding.__file__), "RibbonDataFile2.dat"), os.path.join(ConfigDirectory, "RibbonDataFile2.dat"))
    except:
        if Parameters.DEBUG_MODE:
            StandardFunctions.Print(f"Ribbon UI: something went wrong copying the datafiles to the new location. Error:\n{traceback.format_exc(), 'Error'}")
        pass

if Settings.GetStringSetting("BackupFolder") == os.path.join(os.path.dirname(FCBinding.__file__), "BackupFolder"):
    try:
        Settings.SetStringSetting("BackupFolder", os.path.join(ConfigDirectory, "Backups"))
        if os.path.exists(os.path.join(os.path.dirname(FCBinding.__file__), "Backups")):
            shutil.copytree(os.path.join(os.path.dirname(FCBinding.__file__), "Backups"), os.path.join(ConfigDirectory, "Backups"))
    except Exception:
        if Parameters.DEBUG_MODE:
            StandardFunctions.Print(f"Ribbon UI: something went wrong copying the backups to the new location. Error:\n{traceback.format_exc(), 'Error'}")
        pass

# check if there is a "RibbonStructure.json". if not create one
file = os.path.join(ConfigDirectory, "RibbonStructure.json")
file_default = os.path.join(ConfigDirectory, "RibbonStructure_default.json")
source = os.path.join(os.path.dirname(FCBinding.__file__), "CreateStructure.txt")
source_default = os.path.join(
    os.path.dirname(FCBinding.__file__), "CreateStructure.txt"
)

NewDefaultNeeded = True
ribbonStructureVersion = Parameters_Ribbon.Settings.GetIntSetting("RibbonStructureVersion")
if ribbonStructureVersion >= CurrentStructureVersion:
    NewDefaultNeeded = False

# check if file exits
fileExists = os.path.exists(file)

# Check if the json file is not corrupted
if fileExists is True:  
    try:   
        with open(file, "r") as file_check:
            json.load(file_check)
    except Exception as e:
        # Store  the current corrupted file
        #
        # Create a suffix with the date
        Suffix = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Create a backup name
        FileName = f"RibbonStructure_{Suffix}.json"
        Path = os.path.join(ConfigDirectory, "Error files")
        # If the backup folder doesn't exists, create it
        if os.path.exists(Path) is False:
            os.makedirs(Path)
        errorFile = os.path.join(Path, FileName)
        # Copy the file
        shutil.copy(file, errorFile)
        # If present, copy the logfile as well
        logFile = os.path.join(App.getUserAppDataDir(), "FreeCAD.log")
        logFileCopy = os.path.join(Path, f"FreeCAD_{Suffix}.log")
        if os.path.exists(logFile):
            shutil.copy(logFile, logFileCopy)

        # Create a new json file
        layout = Parameters_Ribbon.Settings.GetStringSetting("Layout")
        if layout == "":
            layout = "Default"
        restoreRibbonStructure(layout)
        
        # Print a message that the ribbon structure has ben reverted to default
        StandardFunctions.Print(translate("FreeCAD Ribbon", 
            f"""Ribbon UI: RibbonStructure.json got corrupted. A new file is created\nYou can find the corruped file in {Path}"""), "Error")
        # Print the error message, so that it is on the log
        StandardFunctions.Print(translate("FreeCAD Ribbon", "Traceback: \n") + str(e.with_traceback(e.__traceback__)) + "\n in " + os.path.join(ConfigDirectory, "RibbonStructure.json"), "Error")

# if there is no ribbonStructure.json, copy and rename
if fileExists is False:
    layout = Parameters_Ribbon.Settings.GetStringSetting("Layout")
    if layout == "":
        layout = "Default"
    restoreRibbonStructure(layout)
    
# Make sure that the parameter for the ribbon structure is correct
if os.path.exists(Settings.GetStringSetting("RibbonStructure")) is False:
    Settings.SetStringSetting("RibbonStructure", os.path.join(ConfigDirectory, "RibbonStructure.json"))
    
# Make sure that the parameter for the backup folder is correct
if os.path.exists(Settings.GetStringSetting("BackupFolder")) is False:
    Settings.SetStringSetting("BackupFolder", os.path.join(ConfigDirectory, "Backups"))

# remove the test workbench
try:    
    Gui.removeWorkbench("TestWorkbench")
except Exception:
    pass

# If the NXT addon is installed, make sure that some settings are disabled
#
# Menubar off = MenuButton on
try:
    preferences = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Nxt")
    preferences.SetBool("MenuButton", True)
    App.saveParameter()
except Exception:
    pass
# Nxt toolbar off
try:
    preferences = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Nxt")
    preferences.SetBool("ToolStrip", False)
    App.saveParameter()
except Exception:
    pass

# Get the overlay settings
preferences_DockWindows = App.ParamGet("User parameter:BaseApp/Preferences/DockWindows")
if preferences_DockWindows.GetBool("ActivateOverlay") is True:
    Parameters.USE_OVERLAY = True
    if Parameters.OVERLAYSTATE == 2:
        state = Parameters_Ribbon.Settings.GetStringSetting("StoredOverlayState")
        if state != "":
            OverlayParam_Top = App.ParamGet("User parameter:BaseApp/MainWindow/DockWindows/OverlayTop")
            # Set the new string in parameters
            OverlayParam_Top.SetString("Widgets",state)
            
# In previous versions, the RibbonUI disabled the searchbar toolbar. Now the searchbar in the RibbonUI will follow the searchbar settings.
# Therefore the first time the setting for the searchbar toolbar must be re-enabled.
ReEnableSearchBar = Parameters_Ribbon.Settings.GetBoolSetting("ReEnableSearchBar")
if ReEnableSearchBar is None or ReEnableSearchBar is True:
    try:
        preferences = App.ParamGet("User parameter:BaseApp/Preferences/Mod/SearchBar")
        preferences.SetBool("EnableToolbars", True)
        App.saveParameter()
        Parameters_Ribbon.Settings.SetBoolSetting("ReEnableSearchBar", False)
    except Exception:
        pass

# If the NXT addon is installed, make sure that some settings are disabled
#
# Menubar off = MenuButton on
try:
    preferences = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Nxt")
    preferences.SetBool("MenuButton", True)
    App.saveParameter()
except Exception:
    pass
# Nxt toolbar off
try:
    preferences = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Nxt")
    preferences.SetBool("ToolStrip", False)
    App.saveParameter()
except Exception:
    pass

# If AutoLoadModule is equal to the last used Module, the panels are not loaded properly
# Make sure that this not happes, by changing the parameters
try:
    preferences = App.ParamGet("User parameter:BaseApp/Preferences/General")
    AutoLoadModule = preferences.GetString("AutoloadModule")
    LastUsedModule = preferences.GetString("LastModule")
    if AutoLoadModule == LastUsedModule:
        preferences.SetString("LastModule", "NoneWorkbench")
    if Parameters.DEBUG_MODE is True:
        StandardFunctions.Print(f"Ribbon UI: the 'LastModule' Parameter was set to {LastUsedModule}", 'Warning')
except Exception:
    pass    

try:   
    print(translate("FreeCAD Ribbon", "Activating Ribbon UI...")) 

    if Parameters.HIDE_TITLEBAR_FC is False:
        mw.setWindowFlags(Qt.WindowType.WindowFullscreenButtonHint)
        mw.workbenchActivated.connect(FCBinding.run)
        # Set the mainwindow to the last state
        if Parameters_Ribbon.Settings.GetStringSetting("MainWindow") == "Maximized":
            mw.showMaximized()

    # Hide the Titlebar of FreeCAD
    if Parameters.HIDE_TITLEBAR_FC is True:
        # make a customized toolbar and hide all the buttons.
        # This works better than a frameless window
        mw.setWindowFlags(Qt.WindowType.CustomizeWindowHint)
        mw.setWindowFlag(Qt.WindowType.WindowMinMaxButtonsHint, False)
        mw.setWindowFlag(Qt.WindowType.WindowCloseButtonHint, False)
        # Connect the ribbon when the workbench is activated
        mw.workbenchActivated.connect(FCBinding.run)
        # Set the mainwindow to the last state
        if Parameters_Ribbon.Settings.GetStringSetting("MainWindow") == "Maximized":
            mw.showMaximized()
        # Normally after setting the window frameless you show the window with mw.show()
        # This is now done in FCBinding with an eventfilter class
        StandardFunctions.Print(translate("FreeCAD Ribbon", "Ribbon UI: FreeCAD loaded without titlebar"))

    Ribbon = mw.findChild(QDockWidget, "Ribbon")
    Ribbon.show()
            
except:
    if Parameters.DEBUG_MODE is True:
        StandardFunctions.Print(f"Ribbon UI: something went loading the RibbonUI. Error:\n{traceback.format_exc()}", 'Error')

Gui.addLanguagePath(os.path.join(os.path.dirname(FCBinding.__file__), "translations"))
Gui.updateLocale()
