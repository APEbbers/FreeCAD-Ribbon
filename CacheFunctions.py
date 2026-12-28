# *************************************************************************
# *                                                                       *
# * Copyright (c) 2019-2024 Paul Ebbers                                   *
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
import FreeCAD as App
import FreeCADGui as Gui
import os
from PySide.QtGui import QIcon, QPixmap, QAction, QGuiApplication
from PySide.QtWidgets import (
    QListWidgetItem,
    QTableWidgetItem,
    QListWidget,
    QTableWidget,
    QToolBar,
    QToolButton,
    QComboBox,
    QPushButton,
    QMenu,
    QWidget,
    QLineEdit,
    QSizePolicy,
    QRadioButton,
    QLabel,
    QProgressBar,
    QWidgetAction,
)
from PySide.QtCore import Qt, SIGNAL, Signal, QObject, QThread, QSize, QEvent
import sys
import json
from datetime import datetime
import shutil
import Standard_Functions_Ribbon as StandardFunctions
from Standard_Functions_Ribbon import CommandInfoCorrections
import Standard_Functions_Ribbon as StandardFunctions
from Standard_Functions_Ribbon import CommandInfoCorrections
import Parameters_Ribbon
from Parameters_Ribbon import Parameters
import Serialize_Ribbon
import webbrowser
import StyleMapping_Ribbon
import requests
import FCBinding
import traceback
import subprocess

# Get the resources
ConfigDirectory = Parameters.CONFIG_DIR
pathIcons = Parameters.ICON_LOCATION
pathStylSheets = Parameters.STYLESHEET_LOCATION
pathUI = Parameters.UI_LOCATION
pathScripts = os.path.join(ConfigDirectory, "Scripts")
pathPackages = os.path.join(os.path.dirname(__file__), "Resources", "packages")
pathBackup = Parameters.BACKUP_LOCATION
sys.path.append(ConfigDirectory)
sys.path.append(pathIcons)
sys.path.append(pathStylSheets)
sys.path.append(pathUI)
sys.path.append(pathPackages)
sys.path.append(pathBackup)


# Define the translation
translate = App.Qt.translate

ReproAdress: str = ""

IsChanged = False

# Set the data file version. Triggeres an question if an update is needed
DataFileVersion = "1.6"

ribbonStructure = {}

# Define list of the workbenches, toolbars and commands on class level
List_Workbenches = []
StringList_Toolbars = []
List_WorkBenchToolBarItems = []
List_Commands = []

# Create lists for the several list in the json file.
List_IgnoredToolbars = []
List_IconOnly_Toolbars = []
List_QuickAccessCommands = []
List_IgnoredWorkbenches = []
Dict_RibbonCommandPanel = {}
Dict_CustomToolbars = {}
Dict_DropDownButtons = {}
Dict_NewPanels = {}

List_IgnoredToolbars_internal = []

# Create the lists for the deserialized icons
List_CommandIcons = []
List_WorkBenchIcons = []

# Create a tomporary list for newly added dropdown buttons
newDDBList = []

def CreateCache(RestartFreeCAD=False):
    ribbonStructure = {}
    # Get the main window and the ribbon
    mw = Gui.getMainWindow()
    RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
    if RibbonBar is not None:
        ribbonStructure = RibbonBar.ribbonStructure
    else:
        # read ribbon structure from JSON file
        if os.path.exists(Parameters.RIBBON_STRUCTURE_JSON) is False:
            #Create the new folder for the data
            if not os.path.exists(ConfigDirectory):
                os.makedirs(ConfigDirectory)
            Parameters.RIBBON_STRUCTURE_JSON = os.path.join(ConfigDirectory, "RibbonStructure.json")        
        with open(Parameters.RIBBON_STRUCTURE_JSON, "r") as file:
            ribbonStructure.update(json.load(file))
    if bool(ribbonStructure) is False:
        StandardFunctions.Print(translate("FreeCAD Ribbon", "No file named ribbonStructur.json present.\nNo cache is created!"), "Warning")
        return
    
    # Create a progressbar
    progressBar = QProgressBar(minimum=0, value=0)
    progressBar.setParent(mw)
    # Make sure that the dialog stays on top
    session_id = ""
    try:
        session_id = subprocess.getoutput("env | grep -E -i 'x11|xorg|wayland'").split()[1].split("=")[1]
    except Exception:
        pass
    progressBar.raise_()
    if session_id == "wayland":
        progressBar.setWindowFlag(Qt.WindowType.CustomizeWindowHint)
        progressBar.setWindowFlags(Qt.WindowType.Tool| Qt.WindowType.Dialog)
    else:
        progressBar.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)
    progressBar.setWindowFlag(Qt.WindowType.CustomizeWindowHint, True)
    progressBar.setWindowFlag(Qt.WindowType.WindowMinMaxButtonsHint, False)
    progressBar.setWindowFlag(Qt.WindowType.WindowMinimizeButtonHint, True)
    progressBar.setWindowFlag(Qt.WindowType.WindowCloseButtonHint, False)
    progressBar.setMinimumSize(400, 20)

    # Get the stylesheet from the main window and use it for this form
    (
        progressBar.setStyleSheet(
            "background-color: "
            + "none"
            + ";color: "
            + "none"
            + ";"
        )
    )
    progressBar.setMaximum(5)
    progressBar.setValue(0)

    # Load the workbenches
    loadAllWorkbenches(
        FinishMessage=translate("FreeCAD Ribbon", "Ribbon UI: Data file is created."),
        progressBar=progressBar,
        maximum=progressBar.maximum(),
    )

    # clear the lists first
    StringList_Toolbars.clear()
    List_Commands.clear()

    # get the system language
    FreeCAD_preferences = App.ParamGet("User parameter:BaseApp/Preferences/General")
    FCLanguage = FreeCAD_preferences.GetString("Language")

    # --- Workbenches ----------------------------------------------------------------------------------------------
    #
    # Create a list of all workbenches with their icon
    progressBar.setFormat(translate("FreeCAD Ribbon", "Create workbench list"))
    progressBar.setValue(progressBar.value() + 1)
    #
    List_Workbenches.clear()
    for WorkBenchName in Gui.listWorkbenches().keys():
        try:
            if str(WorkBenchName) != "" or WorkBenchName is not None:
                if str(WorkBenchName) != "NoneWorkbench":
                    # Gui.activateWorkbench(WorkBenchName)
                    WorkBench = Gui.getWorkbench(WorkBenchName)
                    # Get the toolbar items
                    ToolbarItems: dict = WorkBench.getToolbarItems()
                    # Update the toolbar items with corrections
                    ToolbarItems: dict = StandardFunctions.CorrectGetToolbarItems(
                        ToolbarItems
                    )

                    IconName = ""
                    IconName = str(Gui.getWorkbench(WorkBenchName).Icon)
                    WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText
                    WorkbenchTitleTranslated = StandardFunctions.TranslationsMapping(
                        WorkBenchName, WorkbenchTitle
                    )
                    List_Workbenches.append(
                        [
                            str(WorkBenchName),
                            IconName,
                            WorkbenchTitle,
                            ToolbarItems,
                            WorkbenchTitleTranslated,
                        ]
                    )
        except Exception:
            pass

    # --- Toolbars ----------------------------------------------------------------------------------------------
    #
    # Go through the list of workbenches
    #
    tempDict = {}
    #
    progressBar.setFormat(translate("FreeCAD Ribbon", "Create toolbar list"))
    progressBar.setValue(progressBar.value() + 1)
    #
    i = 0
    for WorkBench in List_Workbenches:
        wbToolbars = []
        if (
            WorkBench[0] != "General"
            and WorkBench[0] != ""
            and WorkBench[0] is not None
        ):
            # Gui.activateWorkbench(WorkBench[0])
            wbToolbars = Gui.getWorkbench(WorkBench[0]).listToolbars()
            # Go through the toolbars
            for Toolbar in wbToolbars:
                ToolBarTtranslated = StandardFunctions.TranslationsMapping(
                    WorkBench[0], Toolbar
                )
                StringList_Toolbars.append(
                    [Toolbar, WorkBench[2], WorkBench[0], ToolBarTtranslated]
                )
                
                # Check if the ribbonstructure needs updated
                if WorkBench[0] in ribbonStructure["workbenches"]:
                    for ToolbarName, commands in ribbonStructure["workbenches"][WorkBench[0]]["toolbars"].items():
                        if Toolbar.lower() == ToolbarName.lower():
                            StandardFunctions.add_keys_nested_dict(tempDict, ["workbenches", WorkBench[0], "toolbars", Toolbar])
                            tempDict["workbenches"][WorkBench[0]]["toolbars"][Toolbar] = commands
                        if ToolbarName == "order":
                                tempList = []
                                StandardFunctions.add_keys_nested_dict(tempDict, ["workbenches", WorkBench[0], "toolbars", "order"])
                                for item in tempDict["workbenches"][WorkBench[0]]["toolbars"]["order"]:
                                    if item.lower() == Toolbar.lower():
                                        tempList.append(Toolbar)
                                tempDict["workbenches"][WorkBench[0]]["toolbars"]["order"] = tempList
                   
                if WorkBench[0] in ribbonStructure["customToolbars"]:
                    for customToolBar in ribbonStructure["customToolbars"][WorkBench[0]].keys():
                        for CommandName, parent in ribbonStructure["customToolbars"][WorkBench[0]][customToolBar]["commands"].items():
                            if parent.lower() == Toolbar.lower():
                                StandardFunctions.add_keys_nested_dict(tempDict, ["customToolbars", WorkBench[0], customToolBar, "commands", CommandName])
                                tempDict["customToolbars"][WorkBench[0]][customToolBar]["commands"][CommandName] = Toolbar
                                
            if "workbenches" in tempDict and WorkBench[0] in tempDict["workbenches"]:
                ribbonStructure["workbenches"][WorkBench[0]] = tempDict["workbenches"][WorkBench[0]]
            if "customToolbars" in tempDict and WorkBench[0] in tempDict["customToolbars"]:
                ribbonStructure["customToolbars"][WorkBench[0]] = tempDict["customToolbars"][WorkBench[0]]
    
    # Writing to ribbonStructure.json
    JsonFile = Parameters.RIBBON_STRUCTURE_JSON
    with open(JsonFile, "w") as outfile:
        json.dump(ribbonStructure, outfile, indent=4)
    
    # Add the custom toolbars
    CustomToolbars = List_ReturnCustomToolbars()
    for Customtoolbar in CustomToolbars:
        StringList_Toolbars.append(Customtoolbar)
    CustomToolbars = List_ReturnCustomToolbars_Global()
    for Customtoolbar in CustomToolbars:
        StringList_Toolbars.append(Customtoolbar)

    # --- Commands ----------------------------------------------------------------------------------------------
    #
    # Create a list of all commands with their icon
    progressBar.setFormat(translate("FreeCAD Ribbon", "Create command list"))
    progressBar.setValue(progressBar.value() + 1)
    #
    List_Commands.clear()
    # Create a list of command names
    CommandNames = []
    for i in range(len(List_Workbenches)):
        # Gui.activateWorkbench(List_Workbenches[i][0])
        WorkBench = Gui.getWorkbench(List_Workbenches[i][0])
        WorkBenchName = List_Workbenches[i][0]
        # Get the toolbar items
        ToolbarItems: dict = WorkBench.getToolbarItems()
        # Update the toolbar items with corrections
        ToolbarItems: dict = StandardFunctions.CorrectGetToolbarItems(ToolbarItems)

        for key, value in list(ToolbarItems.items()):
            for j in range(len(value)):
                if value[j] != "Std_Workbench":
                    CommandName = GetCommand(value[j])
                    if CommandName != "":
                        if CommandName.startswith("Std_"):
                            Item = [CommandName, "Standard"]
                        else:
                            Item = [CommandName, WorkBenchName]
                        IsInList = False
                        for CommandNamesItem in CommandNames:
                            if CommandNamesItem == Item:
                                IsInList = True
                                break
                        if IsInList is False:
                            CommandNames.append(Item)
        # Add commands that are not in any toolbars
        for commandNamesItem in Gui.listCommands():
            CommandName_2 = GetCommand(commandNamesItem)
            if CommandName_2 != "":
                if CommandName_2.lower().startswith("std_"):
                    inList = False
                    for CommandName in CommandNames:
                        if CommandName[0] == CommandName_2:
                            inList = True
                    
                    # Skip "Std_Workbench".
                    if commandNamesItem == "Std_Workbench":
                        continue
                    
                    if inList is False:                    
                        CommandNames.append([CommandName_2, "Standard"])
                else:
                    inList = False
                    for CommandName in CommandNames:
                        if CommandName[0] == commandNamesItem:
                            inList = True
                    
                    if inList is False:
                        WorkBench = ""
                        for WorkBenchName in List_Workbenches:
                            if CommandName_2.startswith(WorkBenchName[0]) or WorkBenchName[0].startswith(CommandName_2.split("_")[0]):
                                WorkBench = WorkBenchName[0]
                                break
                        Icon = StandardFunctions.returnQiCons_Commands(CommandName_2)
                        if Icon is not None or Icon.isNull() is False:
                            CommandNames.append([CommandName_2, WorkBench])

    # Go through the list
    shadowList = []
    for CommandName in CommandNames:
        # get the command with this name
        ChildCommands = returnDropDownCommands(CommandName[0])
        WorkBenchName = CommandName[1]
        if CommandName is not None and WorkBenchName != "":
            # get the icon for this command
            if CommandInfoCorrections(CommandName[0])["pixmap"] != "":
                IconName = CommandInfoCorrections(CommandName[0])["pixmap"]
            else:
                IconName = ""
            MenuName = CommandInfoCorrections(CommandName[0])["menuText"].replace(
                "&", ""
            )
            MenuNameTranslated = CommandInfoCorrections(CommandName[0])[
                "ActionText"
            ].replace("&", "")
            # Remove numbers from dropdown child commands
            if MenuName.split(" ")[0].isdigit() is True:
                MenuName = MenuName.split(" ")[1]
            if MenuNameTranslated.split(" ")[0].isdigit() is True:
                MenuNameTranslated = MenuNameTranslated.split(" ")[1]
            if len(ChildCommands) > 0:
                if not MenuName.endswith("..."):
                    MenuName = MenuName + "..."
                if not MenuNameTranslated.endswith("..."):
                    MenuNameTranslated = MenuNameTranslated + "..."

            if CommandName[0] not in shadowList:
                List_Commands.append(
                    [
                        CommandName[0],
                        IconName,
                        MenuName,
                        WorkBenchName,
                        MenuNameTranslated,
                    ]
                )
                shadowList.append(CommandName[0])
            # Add children of the commands if there are any
            if len(ChildCommands) > 0:
                for childCommand in ChildCommands:
                    if childCommand[0] not in shadowList:
                        List_Commands.append(
                            [
                                childCommand[0],
                                childCommand[1],
                                childCommand[2],
                                WorkBenchName,
                                childCommand[3],
                            ]
                        )
                        shadowList.append(childCommand[0])

    # add also custom commands
    Toolbars = List_ReturnCustomToolbars()
    for Toolbar in Toolbars:
        WorkbenchTitle = Toolbar[1]
        for WorkBench in List_Workbenches:
            if WorkbenchTitle == WorkBench[2]:
                WorkBenchName = WorkBench[0]
                for CustomCommand in Toolbar[2]:
                    if CustomCommand not in shadowList:
                        CommandName = Gui.Command.get(CustomCommand)
                        if CommandInfoCorrections(CustomCommand)["pixmap"] != "":
                            IconName = CommandInfoCorrections(CustomCommand)["pixmap"]
                        else:
                            IconName = ""
                        MenuName = CommandInfoCorrections(CustomCommand)[
                            "menuText"
                        ].replace("&", "")
                        MenuNameTranslated = CommandInfoCorrections(CustomCommand)[
                            "ActionText"
                        ].replace("&", "")
                        List_Commands.append(
                            [
                                CustomCommand,
                                IconName,
                                MenuName,
                                WorkBenchName,
                                MenuNameTranslated,
                            ]
                        )
                        shadowList.append(CustomCommand)
                        
    Toolbars = List_ReturnCustomToolbars_Global()
    for Toolbar in Toolbars:
        for CustomCommand in Toolbar[2]:
            if CustomCommand not in shadowList:
                CommandName = Gui.Command.get(CustomCommand)
                if CommandInfoCorrections(CustomCommand)["pixmap"] != "":
                    IconName = CommandInfoCorrections(CustomCommand)["pixmap"]
                else:
                    IconName = None
                MenuName = CommandInfoCorrections(CustomCommand)["menuText"].replace(
                    "&", ""
                )
                MenuNameTranslated = CommandInfoCorrections(CustomCommand)[
                    "ActionText"
                ].replace("&", "")
                List_Commands.append(
                    [CustomCommand, IconName, MenuName, Toolbar[1], MenuNameTranslated]
                )
                shadowList.append(CustomCommand)
    # Add general commands
    if int(App.Version()[0]) > 0:
        ListCommands = [
            "Std_Measure",
            "Std_ViewZoomOut",
            "Std_ViewZoomIn",
            "Std_ViewBoxZoom",
            "Part_SelectFilter",
            "Std_UnitsCalculator",
            "Std_Properties",
            "Std_BoxElementSelection",
            "Std_BoxSelection",
        ]
        for CommandName in ListCommands:
            if CommandName not in shadowList:
                if CommandInfoCorrections(CommandName)["pixmap"] != "":
                    IconName = CommandInfoCorrections(CommandName)["pixmap"]
                else:
                    IconName = ""
                MenuName = CommandInfoCorrections(CommandName)["menuText"].replace(
                    "&", ""
                )
                MenuNameTranslated = CommandInfoCorrections(CommandName)[
                    "ActionText"
                ].replace("&", "")
                List_Commands.append(
                    [CommandName, IconName, MenuName, "Standard", MenuNameTranslated]
                )
                shadowList.append(CommandName)
    # Add any command from QToolbars that are not present yet
    buttons = mw.findChildren(QToolButton)
    CommandName = ""
    for button in buttons:
        if button.defaultAction() is not None:
            CommandName = button.defaultAction().data()
        else:
            try:
                CommandName = button.actions()[0].data()
            except Exception:
                try:
                    CommandName = button.actions().data()
                except Exception:
                    pass

                if CommandName != "" and CommandName not in shadowList:
                    if CommandInfoCorrections(CommandName)["pixmap"] != "":
                        IconName = CommandInfoCorrections(CommandName)["pixmap"]
                    else:
                        IconName = ""
                    MenuName = CommandInfoCorrections(CommandName)["menuText"].replace(
                        "&", ""
                    )
                    MenuNameTranslated = CommandInfoCorrections(CommandName)[
                        "ActionText"
                    ].replace("&", "")
                    List_Commands.append(
                        [CommandName, IconName, MenuName, "Standard", MenuNameTranslated]
                    )
                    shadowList.append(CommandName)
                    

    # # re-activate the workbench that was stored.
    # Gui.activateWorkbench(ActiveWB)

    # --- Serialize Icons ------------------------------------------------------------------------------------------
    #
    progressBar.setFormat(translate("FreeCAD Ribbon", "Serialize icons"))
    progressBar.setValue(progressBar.value() + 1)
    #
    WorkbenchIcon = []
    for WorkBenchItem in List_Workbenches:
        WorkBenchName = WorkBenchItem[0]
        Icon = Gui.getIcon(WorkBenchItem[1])
        if Icon is not None and Icon.isNull() is False:
            try:
                SerializedIcon = Serialize_Ribbon.serializeIcon(Icon)

                WorkbenchIcon.append([WorkBenchName, SerializedIcon])
                # add the icons also to the deserialized list
                List_WorkBenchIcons.append([WorkBenchName, Icon])
            except Exception as e:
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(
                        f"{e.with_traceback(e.__traceback__)}", "Warning"
                    )

    CommandIcons = []
    for CommandItem in List_Commands:
        CommandName = CommandItem[0]
        Icon = StandardFunctions.returnQiCons_Commands(CommandName, CommandItem[1])
        if Icon is not None and Icon.isNull() is False:
            try:
                SerializedIcon = Serialize_Ribbon.serializeIcon(Icon)

                CommandIcons.append([CommandName, SerializedIcon])
                # add the icons also to the deserialized list
                List_CommandIcons.append([CommandName, Icon])
            except Exception as e:
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(
                        f"{e.with_traceback(e.__traceback__)}", "Warning"
                    )

    # Write the lists to a data file
    progressBar.setFormat(translate("FreeCAD Ribbon", "Write data files"))
    progressBar.setValue(progressBar.value() + 1)
    #
    # clear the data file. If not exists, create it
    DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
    open(DataFile, "w").close()

    # Open de data file, load it as json and then close it again
    Data = {}
    # Update the data
    Data["dataVersion"] = DataFileVersion
    Data["Language"] = FCLanguage
    Data["List_Workbenches"] = List_Workbenches
    Data["StringList_Toolbars"] = StringList_Toolbars
    Data["List_Commands"] = List_Commands
    Data["WorkBench_Icons"] = WorkbenchIcon
    Data["Command_Icons"] = CommandIcons
    # Write to the data file
    DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
    with open(DataFile, "w") as outfile:
        json.dump(Data, outfile, indent=4)
    outfile.close()

    # Write a time stamp to preferences
    TimeStamp = datetime.now().strftime("%m-%d-%Y, %H:%M:%S")
    Parameters_Ribbon.Settings.SetStringSetting("ReloadTimeStamp", TimeStamp)

    if RestartFreeCAD is True:
        # StandardFunctions.RestartDialog(includeIcons=True)
        StandardFunctions.restart_freecad(True)
    # show the dialog
    progressBar.close()
    return True


# region - helper functions
def GetCommand(CommandName):
    try:
        if len(CommandName.split(", ")) > 1 and CommandName.split(", ")[1].isdigit():
            # Split the commandname
            CommandName_1 = CommandName.split(", ")[0]
            ActionNumber = int(CommandName.split(", ")[1])
            # Get the parent command
            ParentCommand = Gui.Command.get(CommandName_1)
            # If parent is not none, get the action based on the number
            if ParentCommand is not None:
                action = ParentCommand.getAction()[ActionNumber]
                if action.objectName() != "":
                    CommandName = action.objectName()
                    return CommandName
                else:
                    return CommandName
            return CommandName
    except Exception:
        message = f"The command {CommandName} resulted in an error"
        if Parameters.DEBUG_MODE:
            message = message + ".\ntraceback:\n" + traceback.format_exc()
        print(message)
        return ""
    return CommandName


def List_ReturnCustomToolbars():
    """
    Returns custom toolbars as a list.
    each item is a list with:
    [
        Name,
        Workbench Title,
        List of commands
    ]
    """
    # Get the main window of FreeCAD
    mw = Gui.getMainWindow()
    Toolbars = []

    List_Workbenches = Gui.listWorkbenches().copy()
    for WorkBenchName in List_Workbenches:
        WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText
        if str(WorkBenchName) != "" or WorkBenchName is not None:
            if str(WorkBenchName) != "NoneWorkbench":
                # Get the custom toolbars for this workbench
                CustomToolbars: list = App.ParamGet(
                    "User parameter:BaseApp/Workbench/" + WorkBenchName + "/Toolbar"
                ).GetGroups()

                for Group in CustomToolbars:
                    Parameter = App.ParamGet(
                        "User parameter:BaseApp/Workbench/"
                        + WorkBenchName
                        + "/Toolbar/"
                        + Group
                    )
                    Name = Parameter.GetString("Name")

                    ListCommands = []
                    try:
                        # get list of all buttons in toolbar
                        TB = mw.findChildren(QToolBar, Name)
                        allButtons: list = TB[0].findChildren(QToolButton)
                        for button in allButtons:
                            if button.text() == "":
                                continue

                            action = button.defaultAction()
                            if action is not None:
                                Command = action.objectName()
                                ListCommands.append(Command)

                        Toolbars.append([Name, WorkbenchTitle, ListCommands, Name])
                    except Exception:
                        continue

    return Toolbars

def List_ReturnCustomToolbars_Global():
    """
    Returns custom toolbars as a list.
    each item is a list with:
    [
        Name,
        Workbench Title,
        List of commands
    ]
    """
    # Get the main window of FreeCAD
    mw = Gui.getMainWindow()
    Toolbars = []

    # Get the custom toolbars for this workbench
    CustomToolbars: list = App.ParamGet(
        "User parameter:BaseApp/Workbench/Global/Toolbar"
    ).GetGroups()

    for Group in CustomToolbars:
        Parameter = App.ParamGet(
            "User parameter:BaseApp/Workbench/Global/Toolbar/" + Group
        )
        Name = Parameter.GetString("Name")

        ListCommands = []
        # get list of all buttons in toolbar
        try:
            TB = mw.findChildren(QToolBar, Name)
            allButtons: list = TB[0].findChildren(QToolButton)
            for button in allButtons:
                if button.text() == "":
                    continue

                action = button.defaultAction()
                if action is not None:
                    Command = action.objectName()
                    ListCommands.append(Command)

            Toolbars.append([Name, "Global", ListCommands, Name])
        except Exception:
            continue

    return Toolbars

def Dict_ReturnCustomToolbars(WorkBenchName):
    """_summary_

    Args:
        WorkBenchName (string): the internal name of the workbench

    Returns:
        dict: a dict with the toolbar name as key and a list of commandnames as value
    """
    # Get the main window of FreeCAD
    mw = Gui.getMainWindow()
    Toolbars = {}

    if str(WorkBenchName) != "" or WorkBenchName is not None:
        if str(WorkBenchName) != "NoneWorkbench":
            # Get the custom toolbars for this workbench
            CustomToolbars: list = App.ParamGet(
                "User parameter:BaseApp/Workbench/" + WorkBenchName + "/Toolbar"
            ).GetGroups()

            for Group in CustomToolbars:
                Parameter = App.ParamGet(
                    "User parameter:BaseApp/Workbench/"
                    + WorkBenchName
                    + "/Toolbar/"
                    + Group
                )
                Name = Parameter.GetString("Name")

                if Name != "":
                    ListCommands = []
                    # get list of all buttons in toolbar
                    try:
                        TB = mw.findChildren(QToolBar, Name)
                        allButtons: list = TB[0].findChildren(QToolButton)
                        for button in allButtons:
                            if button.text() == "":
                                continue
                            action = button.defaultAction()
                            Command = action.objectName()
                            ListCommands.append(Command)

                            Toolbars[Name] = ListCommands
                    except Exception:
                        continue

    return Toolbars

def Dict_ReturnCustomToolbars_Global():
    """_summary_
    Returns:
        dict: a dict with the toolbar name as key and a list of commandnames as value
    """
    # Get the main window of FreeCAD
    mw = Gui.getMainWindow()
    Toolbars = {}

    # Get the custom toolbars for this workbench
    CustomToolbars: list = App.ParamGet(
        "User parameter:BaseApp/Workbench/Global/Toolbar"
    ).GetGroups()

    for Group in CustomToolbars:
        Parameter = App.ParamGet(
            "User parameter:BaseApp/Workbench/Global/Toolbar/" + Group
        )
        Name = Parameter.GetString("Name")

        IsIgnored = False
        for ToolBar in List_IgnoredToolbars:
            if ToolBar == Name:
                IsIgnored = True

        if Name != "" and IsIgnored is False:
            ListCommands = []
            # get list of all buttons in toolbar
            TB = mw.findChildren(QToolBar, Name)
            allButtons: list = TB[0].findChildren(QToolButton)
            for button in allButtons:
                if button.text() == "":
                    continue
                action = button.defaultAction()
                Command = action.objectName()
                ListCommands.append(Command)
                Toolbars[Name] = ListCommands

    return Toolbars

def returnWorkBenchToolbars(WorkBenchName):
    wbToolbars = []
    try:
        for ToolbarItem in StringList_Toolbars:
            if ToolbarItem[2] == WorkBenchName:
                wbToolbars.append(ToolbarItem[0])
    except Exception:
        Gui.activateWorkbench(WorkBenchName)
        wbToolbars: list = Gui.getWorkbench(WorkBenchName).listToolbars()
    return wbToolbars

def returnToolbarCommands(WorkBenchName):
    try:
        for item in List_Workbenches:
            if item[0] == WorkBenchName:
                return item[3]
    except Exception:
        Gui.activateWorkbench(WorkBenchName)
        Toolbars = Gui.getWorkbench(WorkBenchName).getToolbarItems()
        return Toolbars

def returnDropDownCommands(commandName):
    Commands = []
    if commandName is not None:
        command = Gui.Command.get(commandName)
        if command is not None:
            if len(command.getAction()) > 1:
                for i in range(len(command.getAction()) - 1):
                    action = command.getAction()[i]
                    if action is not None and (
                        action.icon() is not None and not action.icon().isNull()
                    ):
                        IconName = StandardFunctions.CommandInfoCorrections(action.objectName())["pixmap"]
                        Commands.append(
                            [
                                action.objectName(),
                                IconName,
                                action.text(),
                                action.text(),
                            ]
                        )
    return Commands

def loadAllWorkbenches(FinishMessage="", progressBar: QProgressBar = None, maximum = 0):        
    # Temporarily disable popups for the some workbenches like the BIM workbench. They need to have a parameter to disable certain popups
    ListPreferences = [
        ["User parameter:BaseApp/Preferences/Mod/BIM", "FirstTime"],
        ["User parameter:BaseApp/Preferences/Mod/SearchBar", "ShowChangeDialog"]
    ]
    ListPreferencesToReset = []
    for item in ListPreferences:
        preferences = App.ParamGet(item[0])
        Value = preferences.GetBool(item[1])
        if Value is True:
            preferences.SetBool(item[1], False)
            ListPreferencesToReset.append(item)
    
    activeWorkbench = Gui.activeWorkbench().name()
    progressBar.show()
    lst = Gui.listWorkbenches()
    progressBar.setMaximum(len(lst) - 1 + maximum)
    for i, wb in enumerate(lst):
        try:
            msg = (
                translate("FreeCAD Ribbon", "Loading workbench ")
                + wb
                + " ("
                + str(i + 1)
                + "/"
                + str(len(lst))
                + ")"
            )
            print(msg)
            progressBar.setFormat(msg)
            progressBar.setValue(i)
            Gui.updateGui()  # Probably slower with this, because it redraws the entire GUI with all tool buttons changed etc. but allows the label to actually be updated, and it looks nice and gives a quick overview of all the workbenches…
            Gui.activateWorkbench(wb)
            List_Workbenches.append(wb)
        except Exception:
            pass
    if FinishMessage != "":
        print(FinishMessage)
    Gui.activateWorkbench(activeWorkbench)
    
    # Reset preferences if needed
    for item in ListPreferencesToReset:
        preferences = App.ParamGet(item[0])
        preferences.SetBool(item[1], True)
            
    return
# endregion---------------------------------------------------------------------------------------

def DownLoadIcons():
    PathList = []

    url = 'https://raw.githubusercontent.com/FreeCAD/FreeCAD/main/src/Gui/Icons/3dx_pivot.png'
    
    
    response = requests.get(url, timeout=10)
    response.raise_for_status() # proper handle HTTP errors

    file_content = response.text
    print(f"HTTP status: {response.status_code}")

    with open("setup.py", "w") as file:
        file.write(file_content)

        
def CheckDataFileVersion(Restart = True):
    DataFileIsUpToDate = True
    
    # Check if there is a datafile. if not, ask the user to create one.
    DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
    if os.path.exists(DataFile) is False:
        Question = translate(
            "FreeCAD Ribbon",
            "The first time, a data file must be generated!\n"
            "This can take a while! Do you want to proceed?",
        )
        Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
        if Answer == "yes":
            DataFileIsUpToDate = CreateCache(RestartFreeCAD=Restart)
            return True
        else:
            return DataFileIsUpToDate

    # region - Load data------------------------------------------------------------------
    #
    Data = {}
    # read ribbon structure from JSON file
    with open(DataFile, "r") as file:
        Data.update(json.load(file))
    file.close()

    DataUpdateNeeded = False
    try:
        FileVersion = Data["dataVersion"]
        if FileVersion != DataFileVersion:
            DataUpdateNeeded = True
    except Exception:
        DataUpdateNeeded = True
    if DataUpdateNeeded is True:
        Question = translate(
            "FreeCAD Ribbon",
            "The current data file is based on an older format!\n"
            "It is important to update the data!\n"
            "Do you want to proceed?\n"
            "This can take a while!",
        )

        Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
        if Answer == "yes":
            DataFileIsUpToDate = CreateCache(RestartFreeCAD=Restart)
            return False
    if DataUpdateNeeded is False:
        return True

    # get the system language
    FreeCAD_preferences = App.ParamGet("User parameter:BaseApp/Preferences/General")
    try:
        FCLanguage = FreeCAD_preferences.GetString("Language")
        # Check if the language in the data file machtes the system language
        IsSystemLanguage = True
        if FCLanguage != Data["Language"]:
            IsSystemLanguage = False
        # If the languguage doesn't match, ask the user to update the data
        if IsSystemLanguage is False:
            Question = translate(
                "FreeCAD Ribbon",
                "The data was generated for a differernt language!\n"
                "Do you want to update the data?\n"
                "This can take a while!",
            )

            Answer = StandardFunctions.Mbox(
                Question, "FreeCAD Ribbon", 1, "Question"
            )
            if Answer == "yes":
                DataFileIsUpToDate = CreateCache(RestartFreeCAD=Restart)
                return False
        else:
            return True
                 
    except Exception:
        pass

    # test if List_Commands is correct
    i = 5
    if len(List_Commands) > 0:
        for item in List_Commands:
            if len(item) < 5:
                i = len(item)
                break
    if i < 5:
        Question = translate(
            "FreeCAD Ribbon",
            "It seems that the data file is not up-to-date.\n"
            "Do you want to update the data?\n"
            "This can take a while!",
        )
        Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
        if Answer == "yes":
            DataFileIsUpToDate = CreateCache(RestartFreeCAD=Restart)
            return False
    else:
        return True
    
    return DataFileIsUpToDate