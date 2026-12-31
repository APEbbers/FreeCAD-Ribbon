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
import FreeCAD as App
import FreeCADGui as Gui
import os
from PySide6.QtGui import QIcon, QPixmap, QAction, QGuiApplication
from PySide6.QtWidgets import (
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
    QApplication,
    QDockWidget,
    QMainWindow,
    QAbstractScrollArea,
    QAbstractItemView,   
)
from PySide6.QtCore import Qt, SIGNAL, Signal, QObject, QThread, QSize, QEvent, QEventLoop

import sys
import json
from datetime import datetime, date, timedelta, time
import shutil
import Standard_Functions_Ribbon as StandardFunctions
from Standard_Functions_Ribbon import CommandInfoCorrections, QScopedCursorOverride
import Parameters_Ribbon
from Parameters_Ribbon import Parameters
import Serialize_Ribbon
from CustomWidgets import QuickAccessToolButton, CustomControls
import webbrowser
import StyleMapping_Ribbon
import CacheFunctions
import subprocess
import FCBinding
import traceback

import pyqtribbon_local as pyqtribbon
from pyqtribbon_local.ribbonbar import RibbonMenu, RibbonTitleWidget, RibbonApplicationButton
from pyqtribbon_local.panel import RibbonPanel, RibbonPanelItemWidget, RibbonPanelTitle
from pyqtribbon_local.toolbutton import RibbonToolButton, RibbonButtonStyle
from pyqtribbon_local.separator import RibbonSeparator
from pyqtribbon_local.category import RibbonCategory, RibbonCategoryLayoutButton, RibbonNormalCategory, RibbonContextCategory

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

# import graphical created Ui. (With QtDesigner or QtCreator)
import Design_ui as Design_ui

# Define the translation
translate = App.Qt.translate

# Get the main window of FreeCAD
mw: QMainWindow = Gui.getMainWindow()


class LoadDialog(Design_ui.Ui_Form, QObject):

    ReproAdress: str = ""

    IsChanged = False

    # Set the data file version. Triggeres an question if an update is needed
    DataFileVersion = "1.3"
    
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

    ShowText_Small = False
    ShowText_Medium = False
    ShowText_Large = False

    List_IgnoredToolbars_internal = []

    # Create the lists for the deserialized icons
    List_CommandIcons = []
    List_WorkBenchIcons = []

    # Create a tomporary list for newly added dropdown buttons
    newDDBList = []

    # Create a signal to emit the closeEvent to FCBinding
    closeSignal = Signal()
    
    # Create a list for all listwidget items. Used to switch filters to "All"
    listWidgetItems = []
    listWidgetItems_QC = []
    listWidgetItems_NP = []
    listWidgetItems_DDB = []
    
    isLoaded = False

    def __init__(self, IconList, ribbonStructure, parent=None):

        # Makes "self.on_CreateBOM_clicked" listen to the changed control values instead initial values
        super(LoadDialog, self).__init__()
        
        self.Dict_RibbonCommandPanel = ribbonStructure
        
        # Load the icons for the commands
        self.List_CommandIcons = IconList

        # Set the wait cursor
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        QApplication.processEvents(QEventLoop.ProcessEventsFlag.AllEvents)
        
        # Get the main window from FreeCAD
        mw = Gui.getMainWindow()

        # # this will create a Qt widget from our ui file
        self.form = Gui.PySideUic.loadUi(os.path.join(pathUI, "Design.ui"))

        # Install an event filter to catch events from the main window and act on it.
        self.form.installEventFilter(EventInspector_Ribbon_4(self.form))

        # Get the address of the repository address
        PackageXML = os.path.join(os.path.dirname(__file__), "package.xml")
        self.ReproAdress = StandardFunctions.ReturnXML_Value(
            PackageXML, "url", "type", "website"
        )

        # Make sure that the dialog stays on top
        session_id = ""
        try:
            session_id = subprocess.getoutput("env | grep -E -i 'x11|xorg|wayland'").split()[1].split("=")[1]
        except Exception:
            pass
        self.form.raise_()
        if session_id == "wayland":
            self.form.setParent(parent)
            self.form.setWindowFlag(Qt.WindowType.CustomizeWindowHint)
            self.form.setWindowFlags(Qt.WindowType.Tool| Qt.WindowType.Dialog)
        else:
            self.form.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)
        self.form.setFocus(Qt.FocusReason.PopupFocusReason)

        # Position the dialog in front of FreeCAD
        centerPoint = mw.geometry().center()
        Rectangle = self.form.frameGeometry()
        Rectangle.moveCenter(centerPoint)
        self.form.move(Rectangle.topLeft())

        # Set the size of the window to the previous state
        #
        # Get the previous values
        LayoutDialog_Height = Parameters_Ribbon.Settings.GetIntSetting("LayoutDialog_Height")
        if LayoutDialog_Height == 0 or LayoutDialog_Height is None:
            LayoutDialog_Height = 800
        LayoutDialog_Width = Parameters_Ribbon.Settings.GetIntSetting("LayoutDialog_Width")
        if LayoutDialog_Width == 0 or LayoutDialog_Height is None:
            LayoutDialog_Width = 990
        # set a fixed size to force the form in to shape
        self.form.setFixedSize(LayoutDialog_Width, LayoutDialog_Height)
        # Set the size policy to fixed
        self.form.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        # Set a minimum and maximum size
        self.form.setMinimumSize(600, 600)
        self.form.setMaximumSize(120000, 120000)
        # change the sizepolicy to preferred, to allow stretching
        self.form.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred
        )

        # Set the window title
        self.form.setWindowTitle(translate("FreeCAD Ribbon", "Ribbon design"))

        # Get the style from the main window and use it for this form
        palette = mw.palette()
        self.form.setPalette(palette)
        Style = mw.style()
        self.form.setStyle(Style)
        
        # add a stylesheet entry for the hover color for menus
        StyleSheet_Addition = (
            "QMenu::item:selected, QMenu::menuAction:selected, QMenuBar::item:selected, QComboBox::item:selected, QListView::item:hover, QListView::item:selected {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
            + ";}"
        )
        StyleSheet = self.form.styleSheet() + StyleSheet_Addition
        self.form.setStyleSheet(StyleSheet)

        # load the RibbonStructure.json
        self.ReadJson()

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
                self.on_ReloadWB_clicked(RestartFreeCAD=True)

        # region - Load data------------------------------------------------------------------
        #
        Data = {}
        # read ribbon structure from JSON file
        with open(DataFile, "r") as file:
            Data.update(json.load(file))
        file.close()

        # Load the standard lists for Workbenches, toolbars and commands
        self.List_Workbenches = Data["List_Workbenches"]
        self.StringList_Toolbars = Data["StringList_Toolbars"]
        self.List_Commands = Data["List_Commands"]

        # Load icons for all workbenches
        try:
            for IconItem in Data["WorkBench_Icons"]:
                Icon: QIcon = Serialize_Ribbon.deserializeIcon(IconItem[1])
                item = [IconItem[0], Icon]
                if item not in self.List_CommandIcons:
                    self.List_WorkBenchIcons.append(item)
        except Exception:
            StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
            pass
        
        # Load icons for all commands
        try:
            for CommandItem in self.List_Commands:
                isInList = False
                for IconItem in self.List_CommandIcons:
                    if CommandItem[0] == IconItem[0]:
                        isInList = True
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI: {CommandItem[0]} already present in the list")
                        break
                    
                if isInList is False:
                    # Check first if the icon can be loaded quickly
                    Icon = QIcon()                                  
                    FreeCAD_Icons = os.path.abspath(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons"))
                    for root, dirs, files in os.walk(FreeCAD_Icons):
                        for fileName in files:
                            if CommandItem[0] == fileName.split(".")[0]:
                                Icon = QIcon()
                                Icon.addPixmap(QPixmap(os.path.join(root, fileName)))
                                # Print a message when debug mode is enabled
                                if Parameters.DEBUG_MODE:
                                    StandardFunctions.Print(f"Ribbon UI: {fileName} created from resources")
                    
                    if Icon is None or (Icon is not None and Icon.isNull()):
                        IconName = StandardFunctions.CommandInfoCorrections(CommandItem[0])["pixmap"]      
                        Icon = StandardFunctions.returnQiCons_Commands(CommandItem[0], IconName)
                        # Print a message when debug mode is enabled
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI: Icon for {CommandItem[0]} retrieved from FreeCAD")
                                    
                    # If the Icon is still none or empty, get it from the datafile
                    if Icon is None or (Icon is not None and Icon.isNull()):
                        for IconItem in Data["Command_Icons"]:
                            if IconItem[0] == CommandItem[0] and IconItem[0] != "" and CommandItem[0] != "":
                                Icon: QIcon = Serialize_Ribbon.deserializeIcon(IconItem[1])
                                # Print a message when debug mode is enabled
                                if Parameters.DEBUG_MODE:
                                    StandardFunctions.Print(f"Ribbon UI: Icon for {CommandItem[0]} retrieved from data file")
                    
                    # Add the icon to the icon list
                    item = [CommandItem[0], Icon]
                    self.List_CommandIcons.append(item)
        except Exception as e:
            StandardFunctions.Print(f"{e.with_traceback(e.__traceback__)}", 'Warning')
            pass

        # check if the list with workbenches is up-to-date
        missingWB = []
        for WorkBenchName in Gui.listWorkbenches():
            for j in range(len(self.List_Workbenches)):
                if (
                    WorkBenchName == self.List_Workbenches[j][0]
                    or WorkBenchName == "NoneWorkbench"
                ):
                    break
                if j == len(self.List_Workbenches) - 1:
                    missingWB.append(WorkBenchName)
        if len(missingWB) > 0:
            ListWB = "  "
            for WB in missingWB:
                ListWB = ListWB + WB + "\n" + "  "
            Question = translate(
                "FreeCAD Ribbon",
                "The following workbenches were installed after the last data update: \n"
                "{}\n\n"
                "Do you want to update the data?\n"
                "This can take a while!",
            ).format(ListWB)
            Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
            if Answer == "yes":
                self.on_ReloadWB_clicked(RestartFreeCAD=True)

        # Add dropdownbuttons to the list of commands
        try:
            for DropDownCommand, Commands in self.Dict_RibbonCommandPanel[
                "dropdownButtons"
            ].items():
                if isinstance(Commands, list):
                    CommandName = Commands[0][0]
                    IconName = ""
                    for CommandItem in self.List_Commands:
                        if CommandItem[0] == CommandName:
                            IconName = StandardFunctions.CommandInfoCorrections(
                                CommandItem[1]
                            )["pixmap"]
                    self.List_Commands.append(
                        [
                            DropDownCommand,
                            IconName,
                            DropDownCommand.split("_")[0],
                            "General",
                            DropDownCommand.split("_")[0],
                        ]
                    )
                else:
                    del self.Dict_RibbonCommandPanel["dropdownButtons"]
                    StandardFunctions.Print("dropdownbuttons have wrong format. Please create them again!", "Warning")
        except Exception as e:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
            pass

        # add commands from newpanels to the list of commands
        try:
            for NewPanelWorkBench in self.Dict_NewPanels["newPanels"]:
                for NewPanel in self.Dict_NewPanels["newPanels"][NewPanelWorkBench]:
                    for NewPanelCommand in self.Dict_NewPanels["newPanels"][
                        NewPanelWorkBench
                    ][NewPanel]:
                        # get the icon for this command
                        if CommandInfoCorrections(NewPanelCommand[0])["pixmap"] != "":
                            IconName = CommandInfoCorrections(NewPanelCommand[0])[
                                "pixmap"
                            ]
                        else:
                            IconName = ""
                        MenuName = CommandInfoCorrections(NewPanelCommand[0])[
                            "menuText"
                        ].replace("&", "")
                        MenuNameTranslated = CommandInfoCorrections(NewPanelCommand[0])[
                            "ActionText"
                        ].replace("&", "")
                        self.List_Commands.append(
                            [
                                NewPanelCommand[0],
                                IconName,
                                MenuName,
                                NewPanelWorkBench,
                                MenuNameTranslated,
                            ]
                        )
        except Exception:
            pass
        # endregion

        # region - Load all controls------------------------------------------------------------------
        #
        # laod all controls
        self.LoadControls(False)
        # endregion-----------------------------------------------------------------------------------

        # region - connect controls with functions----------------------------------------------------
        #
        #
        # --- Reload function -------------------
        #
        self.form.LoadWB.clicked.connect(lambda: self.on_ReloadWB_clicked(RestartFreeCAD=True))
        
        # Create the a message to indicate when the last time the data was (re)created.
        TimeStamp = Parameters_Ribbon.Settings.GetStringSetting("ReloadTimeStamp")
        if TimeStamp != "":
            try:
                date_format = "%m-%d-%Y, %H:%M:%S"
                lastDate = datetime.strptime(TimeStamp, date_format)
                deltaDate: timedelta = datetime.now()-lastDate
                deltaDict = StandardFunctions.TimeDeltaToDict(deltaDate)
                # Get the separate values
                delta_days = deltaDict['days']
                delta_hours = deltaDict['hours']
                delta_minutes= deltaDict['minutes']
                # Set the message
                TimeStamp = datetime.strftime(lastDate, "%B %d, %Y, %H:%M:%S")
                self.form.TimeStamp_Reloaded.setText(translate("FreeCAD Ribbon", f"Last reloaded on: {TimeStamp}. This is {delta_days} days, {delta_hours} hour(s) and {delta_minutes} minutes ago."))    
            except Exception:
                pass
        else:
            TimeStamp = "-"
            self.form.TimeStamp_Reloaded.setText(translate("FreeCAD Ribbon", f"Last reloaded on: {TimeStamp}."))

        # --- Initial setup functions -----------
        #
        # Connect the import functions
        self.form.Importlayout_IS.connect(
            self.form.Importlayout_IS,
            SIGNAL("clicked()"),
            self.on_Importlayout_IS_clicked,
        )
        self.form.ImportCustomPanels_IS.connect(
            self.form.ImportCustomPanels_IS,
            SIGNAL("clicked()"),
            self.on_ImportCustomPanels_IS_clicked,
        )
        self.form.ImportDropDownButtons_IS.connect(
            self.form.ImportDropDownButtons_IS,
            SIGNAL("clicked()"),
            self.on_ImportDropDownButtons_IS_clicked,
        )
        self.form.ExportLayout_IS.connect(
            self.form.ExportLayout_IS,
            SIGNAL("clicked()"),
            self.on_ExportLayout_IS_clicked,
        )
        self.form.ImportWorkbench_IS.connect(
            self.form.ImportWorkbench_IS,
            SIGNAL("clicked()"),
            self.on_ImportWorkbench_IS_clicked,
        )

        # Connect the workbench generator
        self.form.GenerateSetup_IS_WorkBenches.connect(
            self.form.GenerateSetup_IS_WorkBenches,
            SIGNAL("clicked()"),
            self.on_GenerateSetup_IS_WorkBenches_clicked,
        )

        # Connect the panel generator
        self.form.GenerateSetup_IS_Panels.connect(
            self.form.GenerateSetup_IS_Panels,
            SIGNAL("clicked()"),
            self.on_GenerateSetup_IS_Panels_clicked,
        )

        # Connect the buttons for the default panel position for custom panels
        self.form.CustomPanelPositionLeft.clicked.connect(
            self.on_CustomPanelPositionLeft_IS_clicked
        )
        self.form.CustomPanelPositionRight.clicked.connect(
            self.on_CustomPanelPositionRight_IS_clicked
        )

        # --- QuickCommandsTab ------------------
        #
        # Connect Add/Remove and move events to the buttons on the QuickAccess Tab
        self.form.Add_Command_QC.connect(
            self.form.Add_Command_QC, SIGNAL("clicked()"), self.on_AddCommand_QC_clicked
        )
        self.form.Remove_Command_QC.connect(
            self.form.Remove_Command_QC,
            SIGNAL("clicked()"),
            self.on_RemoveCommand_QC_clicked,
        )
        self.form.MoveUp_Command_QC.connect(
            self.form.MoveUp_Command_QC,
            SIGNAL("clicked()"),
            self.on_MoveUpCommand_QC_clicked,
        )
        self.form.MoveDown_Command_QC.connect(
            self.form.MoveDown_Command_QC,
            SIGNAL("clicked()"),
            self.on_MoveDownCommand_QC_clicked,
        )

        # Connect the filter for the quick commands on the quickcommands tab
        def FilterQuickCommands_QC():
            self.on_ListCategory_QC_TextChanged()

        # Connect the filter for the quick commands on the quickcommands tab
        self.form.ListCategory_QC.currentTextChanged.connect(FilterQuickCommands_QC)
        # Connect the searchbar for the quick commands on the quick commands tab
        self.form.SearchBar_QC.textChanged.connect(
            self.on_SearchBar_QC_TextChanged
        )
        
        self.form.AddSeparator_QC.connect(self.form.AddSeparator_QC, SIGNAL("clicked()"), self.on_AddSeparator_QC_clicked)
        self.form.RemoveSeparator_QC.connect(self.form.RemoveSeparator_QC, SIGNAL("clicked()"), self.on_RemoveSeparator_QC_clicked)
        

        #
        # --- ExcludePanelsTab ------------------
        #
        # Connect LoadToolbars with the dropdown PanelList_RD on the Ribbon design tab
        def FilterPanels_EP():
            self.on_ListCategory_EP_TextChanged()

        # Connect the filter for the toolbars on the toolbar tab
        self.form.ListCategory_EP.currentTextChanged.connect(FilterPanels_EP)
        # Connect the searchbar for the toolbars on the toolbar tab
        self.form.SearchBar_EP.textChanged.connect(
            self.on_SearchBar_EP_TextChanged
        )
        # Connect Add/Remove events to the buttons on the Toolbars Tab
        self.form.AddPanel_EP.connect(
            self.form.AddPanel_EP, SIGNAL("clicked()"), self.on_AddToolbar_EP_clicked
        )
        self.form.RemovePanel_EP.connect(
            self.form.RemovePanel_EP,
            SIGNAL("clicked()"),
            self.on_RemoveToolbar_EP_clicked,
        )

        #
        # --- IncludeWorkbenchTab ------------------
        #
        # Connect Add/Remove events to the buttons on the Workbench Tab
        self.form.AddWorkbench_IW.connect(
            self.form.AddWorkbench_IW,
            SIGNAL("clicked()"),
            self.on_AddWorkbench_IW_clicked,
        )
        self.form.RemoveWorkbench_IW.connect(
            self.form.RemoveWorkbench_IW,
            SIGNAL("clicked()"),
            self.on_RemoveWorkbench_IW_clicked,
        )
        self.form.MoveUpWorkbench_IW.connect(
            self.form.MoveUpWorkbench_IW,
            SIGNAL("clicked()"),
            self.on_MoveUpWorkbench_IW_clicked,
        )
        self.form.MoveDownWorkbench_IW.connect(
            self.form.MoveDownWorkbench_IW,
            SIGNAL("clicked()"),
            self.on_MoveDownWorkbench_IW_clicked,
        )

        #
        # --- CustomPanelsTab ------------------
        #
        # Connect move and events to the buttons on the Custom Panels Tab
        self.form.MoveUpPanelCommand_CP.connect(
            self.form.MoveUpPanelCommand_CP,
            SIGNAL("clicked()"),
            self.on_MoveUpPanelCommand_CP_clicked,
        )
        self.form.MoveDownPanelCommand_CP.connect(
            self.form.MoveDownPanelCommand_CP,
            SIGNAL("clicked()"),
            self.on_MoveDownPanelCommand_CP_clicked,
        )

        # Connect Add events to the buttons on the Custom Panels Tab for adding commands to the panel
        self.form.AddPanel_CP.connect(
            self.form.AddPanel_CP, SIGNAL("clicked()"), self.on_AddPanel_CP_clicked
        )

        self.form.AddCustomPanel_CP.connect(
            self.form.AddCustomPanel_CP,
            SIGNAL("clicked()"),
            self.on_AddCustomPanel_CP_clicked,
        )

        # Connect LoadWorkbenches with the dropdown WorkbenchList on the Ribbon design tab
        def LoadWorkbenches_CP():
            self.on_WorkbenchList_CP__activated()

        self.form.WorkbenchList_CP.activated.connect(LoadWorkbenches_CP)

        # Connect custom toolbar selector on the Custom Panels Tab
        def CommandList_CP():
            self.on_CustomToolbarSelector_CP_activated()

        self.form.CustomToolbarSelector_CP.activated.connect(CommandList_CP)

        # Set the deletebutton
        self.form.RemovePanel_CP.setIcon(QPixmap(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons", "edit_Cancel.svg")))
        self.form.RemovePanel_CP.setFixedSize(QSize(24,24))
        self.form.RemovePanel_CP.setText("")
        self.form.RemovePanel_CP.setStyleSheet(
            "QPushButton { min-width: 24px;padding: 0px;margin: 0px;}"
             + "QToolTip {"
            + "background-color: #FFFFE1;"
            + "color: black;"
            + "border: black solid 1px;"
            + "border-radius: 2px;}"
        )    
        self.form.RemovePanel_CP.setToolTip(translate("FreeCAD Ribbon", "Remove dropdown button"))
        self.form.RemovePanel_CP.connect(
            self.form.RemovePanel_CP,
            SIGNAL("clicked()"),
            self.on_RemovePanel_CP_clicked,
        )

        #
        # --- CreateNewPanelTab ----------------
        #
        # Connect custom toolbar selector on the Custom Panels Tab
        def CommandList_NP():
            self.on_CustomToolbarSelector_NP_activated()

        self.form.CustomToolbarSelector_NP.activated.connect(CommandList_NP)

        # Set the deletebutton
        self.form.RemovePanel_NP.setIcon(QPixmap(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons", "edit_Cancel.svg")))
        self.form.RemovePanel_NP.setFixedSize(QSize(24,24))
        self.form.RemovePanel_NP.setText("")
        self.form.RemovePanel_NP.setStyleSheet(
            "QPushButton { min-width: 24px;padding: 0px;margin: 0px;}"
             + "QToolTip {"
            + "background-color: #FFFFE1;"
            + "color: black;"
            + "border: black solid 1px;"
            + "border-radius: 2px;}"
        )    
        self.form.RemovePanel_NP.setToolTip(translate("FreeCAD Ribbon", "Remove dropdown button"))
        self.form.RemovePanel_NP.connect(
            self.form.RemovePanel_NP,
            SIGNAL("clicked()"),
            self.on_RemovePanel_NP_clicked,
        )

        self.form.AddCustomToolbar_NP.connect(
            self.form.AddCustomToolbar_NP,
            SIGNAL("clicked()"),
            self.on_AddCustomToolbar_NP_clicked,
        )

        # Connect Add/Remove and move events to the buttons on the QuickAccess Tab
        self.form.AddPanelCommand_NP.connect(
            self.form.AddPanelCommand_NP,
            SIGNAL("clicked()"),
            self.on_AddCommand_NP_clicked,
        )
        self.form.RemovePanelCommand_NP.connect(
            self.form.RemovePanelCommand_NP,
            SIGNAL("clicked()"),
            self.on_RemoveCommand_NP_clicked,
        )
        self.form.MoveUpPanelCommand_NP.connect(
            self.form.MoveUpPanelCommand_NP,
            SIGNAL("clicked()"),
            self.on_MoveUpCommand_NP_clicked,
        )
        self.form.MoveDownPanelCommand_NP.connect(
            self.form.MoveDownPanelCommand_NP,
            SIGNAL("clicked()"),
            self.on_MoveDownCommand_NP_clicked,
        )

        # Connect the filter for the quick commands on the quickcommands tab
        def FilterWorkbench_NP():
            self.on_ListCategory_NP_TextChanged()

        # Connect the filter for the quick commands on the quickcommands tab
        self.form.ListCategory_NP.currentTextChanged.connect(FilterWorkbench_NP)
        # Connect the searchbar for the quick commands on the quick commands tab
        self.form.SearchBar_NP.textChanged.connect(
            self.on_SearchBar_NP_TextChanged
        )

        #
        # --- CreateDropDownButtonTab ----------------
        #
        # Connect the Create dropdown button
        self.form.CreateControl_DDB.connect(
            self.form.CreateControl_DDB,
            SIGNAL("clicked()"),
            self.on_CreateControl_DDB_clicked,
        )

        # Connect  dropdownselector on the create dropdown button Tab
        def CommandList_DDB():
            self.on_CommandList_DDB_activated()

        self.form.CommandList_DDB.activated.connect(CommandList_DDB)

        # Set the deletebutton
        self.form.RemoveControl_DDB.setIcon(QPixmap(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons", "edit_Cancel.svg")))
        self.form.RemoveControl_DDB.setFixedSize(QSize(24,24))
        self.form.RemoveControl_DDB.setText("")
        self.form.RemoveControl_DDB.setStyleSheet(
            "QPushButton { min-width: 24px;padding: 0px;margin: 0px;}"
             + "QToolTip {"
            + "background-color: #FFFFE1;"
            + "color: black;"
            + "border: black solid 1px;"
            + "border-radius: 2px;}"
        )    
        self.form.RemoveControl_DDB.setToolTip(translate("FreeCAD Ribbon", "Remove dropdown button"))
        # Connect the remove dropdown button
        self.form.RemoveControl_DDB.connect(
            self.form.RemoveControl_DDB,
            SIGNAL("clicked()"),
            self.on_RemoveControl_DDB_clicked,
        )

        # Connect Add/Remove and move events to the buttons on the QuickAccess Tab
        self.form.AddCommand_DDB.connect(
            self.form.AddCommand_DDB,
            SIGNAL("clicked()"),
            self.on_AddCommand_DDB_clicked,
        )
        self.form.RemoveCommand_DDB.connect(
            self.form.RemoveCommand_DDB,
            SIGNAL("clicked()"),
            self.on_RemoveCommand_DDB_clicked,
        )
        self.form.MoveUpCommand_DDB.connect(
            self.form.MoveUpCommand_DDB,
            SIGNAL("clicked()"),
            self.on_MoveUpCommand_DDB_clicked,
        )
        self.form.MoveDownCommand_DDB.connect(
            self.form.MoveDownCommand_DDB,
            SIGNAL("clicked()"),
            self.on_MoveDownCommand_DDB_clicked,
        )

        # Connect the filter for the quick commands on the quickcommands tab
        def FilterWorkbench_DDB():
            self.on_ListCategory_DDB_TextChanged()

        # Connect the filter for the quick commands on the quickcommands tab
        self.form.ListCategory_DDB.currentTextChanged.connect(FilterWorkbench_DDB)
        # Connect the searchbar for the quick commands on the quick commands tab
        self.form.SearchBar_DDB.textChanged.connect(
            self.on_SearchBar_DDB_TextChanged
        )

        #
        # --- RibbonDesignTab ------------------
        #
        # Connect LoadWorkbenches with the dropdown WorkbenchList on the Ribbon design tab
        def LoadWorkbenches_RD():
            self.on_WorkbenchList_RD__TextChanged()

        self.form.WorkbenchList_RD.currentTextChanged.connect(LoadWorkbenches_RD)

        # Connect LoadToolbars with the dropdown PanelList_RD on the Ribbon design tab
        def LoadPanels_RD():
            self.on_PanelList_RD__TextChanged()

        # self.form.PanelList_RD.currentTextChanged.connect(LoadPanels_RD)
        self.form.PanelOrder_RD.currentItemChanged.connect(LoadPanels_RD)

        # Connect the icon only checkbox
        self.form.IconOnly_RD.clicked.connect(self.on_IconOnly_RD_clicked)
        # Connect a click event on the tablewidgit on the Ribbon design tab
        self.form.CommandTable_RD.itemClicked.connect(self.on_TableCell_RD_clicked)
        # Connect a change event on the tablewidgit on the Ribbon design tab to change the button text.
        self.form.CommandTable_RD.itemChanged.connect(self.on_TableCell_RD_changed)

        # Connect move events to the buttons on the Ribbon design Tab
        self.form.MoveUp_RibbonCommand_RD.connect(
            self.form.MoveUp_RibbonCommand_RD,
            SIGNAL("clicked()"),
            self.on_MoveUpCommandTable_RD_clicked,
        )
        self.form.MoveDown_RibbonCommand_RD.connect(
            self.form.MoveDown_RibbonCommand_RD,
            SIGNAL("clicked()"),
            self.on_MoveDownCommandTable_RD_clicked,
        )
        self.form.MoveUpPanel_RD.connect(
            self.form.MoveUpPanel_RD,
            SIGNAL("clicked()"),
            self.on_MoveUpPanel_RD_clicked,
        )
        self.form.MoveDownPanel_RD.connect(
            self.form.MoveDownPanel_RD,
            SIGNAL("clicked()"),
            self.on_MoveDownPanel_RD_clicked,
        )
        self.form.PanelOrder_RD.indexesMoved.connect(self.on_PanelOrder_RD_changed)

        self.form.AddSeparator_RD.connect(
            self.form.AddSeparator_RD,
            SIGNAL("clicked()"),
            self.on_AddSeparator_RD_clicked,
        )

        self.form.RemoveSeparator_RD.connect(
            self.form.RemoveSeparator_RD,
            SIGNAL("clicked()"),
            self.on_RemoveSeparator_RD_clicked,
        )
        
        #
        # --- MacroButtons ----------------
        #
        self.form.AddButton.clicked.connect(self.addMacroButton)
        self.form.MacroList.itemClicked.connect(self.MacroListItem_clicked)
        self.form.BrowseIcons.clicked.connect(self.BrowseMacroIcon)
        self.form.RemoveButton.clicked.connect(self.removeMacroButtons)
        self.form.SelectMacro.currentTextChanged.connect(self.selectMacro)

        # --- Form controls ------------------
        #
        # Connect the button UpdateJson with the function on_UpdateJson_clicked
        def UpdateJson():
            self.on_UpdateJson_clicked(self)

        self.form.UpdateJson.connect(self.form.UpdateJson, SIGNAL("clicked()"), UpdateJson)
        self.form.UpdateJson_2.connect(self.form.UpdateJson_2, SIGNAL("clicked()"), UpdateJson)

        # Connect the button Close with the function on_Close_clicked
        self.form.Close.clicked.connect(self.on_Close_clicked)
        self.form.Close_2.clicked.connect(self.on_Close_clicked)
        
        # Connect the button Close with the function on_Close_clicked
        self.form.SaveCurrentLayout.clicked.connect(self.on_SaveCurrentLayout_clicked)
        self.form.SaveCurrentLayout_2.clicked.connect(self.on_SaveCurrentLayout_clicked)

        self.form.RestoreJson.connect(self.form.RestoreJson, SIGNAL("clicked()"), self.on_RestoreJson_clicked)
        self.form.ResetJson.connect(self.form.ResetJson, SIGNAL("clicked()"), self.on_ResetJson_clicked)

        # # connect the change of the current tab event to a function to set the size per tab
        # self.form.tabWidget.currentChanged.connect(self.on_tabBar_currentIndexChanged)

        # Connect the cancel button
        def Cancel():
            self.on_Cancel_clicked(self)

        self.form.Cancel.connect(self.form.Cancel, SIGNAL("clicked()"), Cancel)
        self.form.Cancel_2.connect(self.form.Cancel_2, SIGNAL("clicked()"), Cancel)

        # Connect the help buttons
        def Help():
            self.on_Helpbutton_clicked(self)

        self.form.HelpButton.connect(self.form.HelpButton, SIGNAL("clicked()"), Help)

        # endregion

        # region - Modify controls--------------------------------------------------------------------
        #
        # -- TabWidget
        # Set the first tab activated
        self.form.tabWidget.setCurrentWidget(self.form.tabWidget.widget(0))
        #
        # -- Initial setup tab --
        self.form.DefaultButtonSize_IS_Workbenches.setItemData(
            0, "small", Qt.ItemDataRole.UserRole
        )
        self.form.DefaultButtonSize_IS_Workbenches.setItemData(
            1, "medium", Qt.ItemDataRole.UserRole
        )
        self.form.DefaultButtonSize_IS_Workbenches.setItemData(
            2, "large", Qt.ItemDataRole.UserRole
        )
        self.form.DefaultButtonSize_IS_Panels.setItemData(
            0, "small", Qt.ItemDataRole.UserRole
        )
        self.form.DefaultButtonSize_IS_Panels.setItemData(
            1, "medium", Qt.ItemDataRole.UserRole
        )
        self.form.DefaultButtonSize_IS_Panels.setItemData(
            2, "large", Qt.ItemDataRole.UserRole
        )

        # -- Ribbon design tab --
         # Hide the panel dropdown
        self.form.PanelList_RD.setEnabled(False)
        self.form.PanelList_RD.setHidden(True)
        self.form.label_2.setEnabled(False)
        self.form.label_2.setHidden(True)
        
        # Settings for the table widget
        self.form.CommandTable_RD.setEnabled(True)
        self.form.CommandTable_RD.horizontalHeader().setVisible(True)
        self.form.CommandTable_RD.setColumnWidth(0, 300)
        self.form.CommandTable_RD.resizeColumnToContents(1)
        self.form.CommandTable_RD.resizeColumnToContents(2)
        self.form.CommandTable_RD.resizeColumnToContents(3)

        # -- Form buttons --
        # Get the icon from the FreeCAD help
        helpMenu = mw.findChildren(QMenu, "&Help")[0]
        helpAction = helpMenu.actions()[0]
        helpIcon = helpAction.icon()

        if helpIcon is not None:
            self.form.HelpButton.setIcon(helpIcon)
        self.form.HelpButton.setMinimumHeight(self.form.Close.minimumHeight())
        
        # Hide the correct ok and cancel button when the form is docked or not
        if Parameters.DOCKED_DIALOGS is True:
            self.form.Close.setHidden(True)
            self.form.Cancel.setHidden(True)
            self.form.UpdateJson.setHidden(True)
        else:
            self.form.DockedButtonFrame.setHidden(True)

        # Disable and hide the restore button if the backup function is disabled
        if Parameters.ENABLE_BACKUP is False:
            self.form.RestoreJson.setDisabled(True)
            self.form.RestoreJson.setHidden(True)
        else:
            self.form.RestoreJson.setEnabled(True)
            self.form.RestoreJson.setVisible(True)

        # Set the icon and size for the refresh button
        self.form.LoadWB.setIcon(Gui.getIcon("view-refresh"))
        self.form.LoadWB.setIconSize(QSize(20, 20))
        
        # Restore the cursor
        while QApplication.overrideCursor() is not None:
            QApplication.restoreOverrideCursor()
            
        self.isLoaded = True
        return

    def on_ReloadWB_clicked(self, RestartFreeCAD=False):
        # minimize the dialog
        self.form.hide()
        
        # Create the data file
        CacheFunctions.CreateCache()

        StandardFunctions.RestartDialog(includeIcons=True)

        # show the dialog
        self.form.show()
        
        # Restore the cursor
        QApplication.restoreOverrideCursor()
        
        self.isLoaded = True
        return
    
    # region - Control functions----------------------------------------------------------------------
    # Add all toolbars of the selected workbench to the toolbar list(QComboBox)
    #
    # region - Initial setup tab
    def on_Importlayout_IS_clicked(self):
        JsonFile = StandardFunctions.GetFileDialog(
            Filter="RibbonStructure (*.json)",
            parent=self.form,
            DefaultPath=Parameters.IMPORT_LOCATION,
            SaveAs=False,
        )
        if JsonFile != "":
            self.ReadJson(Section="All", JsonFile=JsonFile)

            self.LoadControls()

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
        return

    def on_ImportCustomPanels_IS_clicked(self):
        JsonFile = StandardFunctions.GetFileDialog(
            Filter="RibbonStructure (*.json)",
            parent=self.form,
            DefaultPath=Parameters.IMPORT_LOCATION,
            SaveAs=False,
        )
        if JsonFile != "":
            self.ReadJson(Section="customToolbars", JsonFile=JsonFile)
            self.ReadJson(Section="newPanels", JsonFile=JsonFile)

            self.LoadControls()

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
        return

    def on_ImportDropDownButtons_IS_clicked(self):
        JsonFile = StandardFunctions.GetFileDialog(
            Filter="RibbonStructure (*.json)",
            parent=self.form,
            DefaultPath=Parameters.IMPORT_LOCATION,
            SaveAs=False,
        )
        if JsonFile != "":
            self.ReadJson(Section="dropdownButtons", JsonFile=JsonFile)

            self.LoadControls()

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
        return

    def on_ExportLayout_IS_clicked(self):
        # Update the ribbon structure file before copy
        self.WriteJson()
        FileName = StandardFunctions.GetFileDialog(
            Filter="RibbonStructure (*.json)",
            parent=self.form,
            DefaultPath=Parameters.EXPORT_LOCATION,
            SaveAs=True,
        )
        if FileName != "":
            shutil.copy(Parameters.RIBBON_STRUCTURE_JSON, FileName)

        return

    def on_ImportWorkbench_IS_clicked(self):
        JsonFile = StandardFunctions.GetFileDialog(
            Filter="RibbonStructure (*.json)",
            parent=self.form,
            DefaultPath=Parameters.IMPORT_LOCATION,
            SaveAs=False,
        )
        if JsonFile != "":
            JsonFile = open(JsonFile)
            data = json.load(JsonFile)
            WorkbenchName = self.form.ImportWorkbenchSelector_IS.currentData(Qt.ItemDataRole.UserRole)[0]
            if "workbenches" in data:
                # Add a key if not present
                StandardFunctions.add_keys_nested_dict(data, ["workbenches", WorkbenchName], endEmpty=True)
                self.Dict_RibbonCommandPanel["workbenches"][WorkbenchName] = data["workbenches"][WorkbenchName]

            self.LoadControls()

            JsonFile.close()

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
        return

    def on_GenerateSetup_IS_WorkBenches_clicked(self):
        items = self.form.WorkbenchList_IS.selectedItems()
        WorkBenchName = ""
        Size = self.form.DefaultButtonSize_IS_Workbenches.currentData(
            Qt.ItemDataRole.UserRole
        )
        WorkBenchList = []

        if len(items) == 0:
            self.form.hide()
            StandardFunctions.Mbox(
                translate("FreeCAD Ribbon", "Please select at least one workbench!"),
                "FreeCAD Ribbon",
                0,
            )
            self.form.show()
            return

        for i in range(len(items)):
            ListWidgetItem: QListWidgetItem = items[i]
            try:
                WorkBenchName = ListWidgetItem.data(Qt.ItemDataRole.UserRole)[0]
                WorkBenchList.append(WorkBenchName)
                self.CreateRibbonStructure_WB(
                    WorkBenchName=WorkBenchName,
                    Size=Size,
                )
            except Exception as e:
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
                else:
                    continue

        # Show a message
        self.form.hide()
        message_1 = translate(
            "FreeCAD Ribbon", "Buttons are set to {} for the following workbenches:\n"
        ).format(Size)
        message_2 = ""
        for WorkBenchName in WorkBenchList:
            message_2 = message_2 + WorkBenchName + "\n" + "  "

        StandardFunctions.Mbox(message_1 + message_2, "FreeCAD Ribbon", 0)
        self.form.show()

        # Load all controls
        self.LoadControls()

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)
        return

    def on_GenerateSetup_IS_Panels_clicked(self):
        items = self.form.Panels_IS.selectedItems()
        Panel = ""
        PanelTitle = ""
        Size = self.form.DefaultButtonSize_IS_Panels.currentData(
            Qt.ItemDataRole.UserRole
        )
        PanelList = []

        if len(items) == 0:
            self.form.hide()
            StandardFunctions.Mbox(
                translate("FreeCAD Ribbon", "Please select at least one panel!"),
                "FreeCAD Ribbon",
                0,
            )
            self.form.show()
            return

        for i in range(len(items)):
            ListWidgetItem: QListWidgetItem = items[i]
            try:
                Panel = ListWidgetItem.data(Qt.ItemDataRole.UserRole)[0]
                PanelTitle = ListWidgetItem.text()
                PanelList.append(PanelTitle)
                self.CreateRibbonStructure_Panels(
                    PanelName=Panel,
                    Size=Size,
                )
            except Exception as e:
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
                else:
                    continue

        self.LoadControls()

        self.form.hide()
        message_1 = translate(
            "FreeCAD Ribbon", "Buttons are set to {} for the following panels:\n"
        ).format(Size)
        message_2 = ""
        for Panel in PanelList:
            message_2 = "\t" + message_2 + Panel + "\n" + "  "

        StandardFunctions.Mbox(message_1 + message_2, "FreeCAD Ribbon", 0)
        self.form.show()

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_CustomPanelPositionLeft_IS_clicked(self):
        if self.form.CustomPanelPositionLeft.isChecked():
            Parameters_Ribbon.Settings.SetStringSetting("CustomPanelPosition", "Left")
            self.form.CustomPanelPositionRight.setChecked(False)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

    def on_CustomPanelPositionRight_IS_clicked(self):
        if self.form.CustomPanelPositionRight.isChecked():
            Parameters_Ribbon.Settings.SetStringSetting("CustomPanelPosition", "Right")
            self.form.CustomPanelPositionLeft.setChecked(False)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

    # endregion---------------------------------------------------------------------------------------

    # region - QuickCommands tab
    def on_ListCategory_QC_TextChanged(self):
        self.FilterCommands_ListCategory(
            self.form.CommandsAvailable_QC,
            self.form.ListCategory_QC,
            self.form.SearchBar_QC,
            False,
        )
        return

    def on_SearchBar_QC_TextChanged(self):
        self.FilterCommands_SearchBar(
            self.form.CommandsAvailable_QC,
            self.form.SearchBar_QC,
            self.form.CommandsSelected_QC,
            self.form.ListCategory_QC,
            False,
        )
        return

    def on_AddCommand_QC_clicked(self):
        self.AddItem(
            SourceWidget=self.form.CommandsAvailable_QC,
            DestinationWidget=self.form.CommandsSelected_QC,
        )

        # Enable the apply button
        self.on_PanelOrder_QC_changed()

        return

    def on_RemoveCommand_QC_clicked(self):
        self.AddItem(
            SourceWidget=self.form.CommandsSelected_QC,
            DestinationWidget=self.form.CommandsAvailable_QC,
        )

        # Enable the apply button
        self.on_PanelOrder_QC_changed()

        return

    def on_MoveUpCommand_QC_clicked(self):
        self.MoveItem(ListWidget=self.form.CommandsSelected_QC, Up=True)

        # Enable the apply button
        self.on_PanelOrder_QC_changed()

        return

    def on_MoveDownCommand_QC_clicked(self):
        self.MoveItem(ListWidget=self.form.CommandsSelected_QC, Up=False)

        # Enable the apply button
        self.on_PanelOrder_QC_changed()

        return
    
    def on_AddSeparator_QC_clicked(self):
        # Define a table widget item
        CommandTable_QCItem = QListWidgetItem()
        CommandTable_QCItem.setText("Separator")
        CommandTable_QCItem.setData(Qt.ItemDataRole.UserRole, "separator")
        
        # Get the last rownumber and set this row with the CommandTable_RDItem
        RowNumber = self.form.CommandsSelected_QC.count()
        if len(self.form.CommandsSelected_QC.selectedItems()) > 0:
            RowNumber = self.form.CommandsSelected_QC.currentRow()
        # # update the data
        CommandTable_QCItem.setData(
            Qt.ItemDataRole.UserRole, f"{RowNumber}_separator"
        )
        self.form.CommandsSelected_QC.insertItem(RowNumber, CommandTable_QCItem)

        # Enable the apply button
        self.on_PanelOrder_QC_changed()
            
        return

    def on_RemoveSeparator_QC_clicked(self):
        CommandTable_QCItem: QListWidgetItem = self.form.CommandsSelected_QC.selectedItems()[0]        
        if CommandTable_QCItem.data(Qt.ItemDataRole.UserRole) == "separator":
            self.form.CommandsSelected_QC.takeItem(self.form.CommandsSelected_QC.row(CommandTable_QCItem))

        # Enable the apply button
        self.on_PanelOrder_QC_changed()

        return
    

    def on_PanelOrder_QC_changed(self):
        Order = []
        for i in range(self.form.CommandsSelected_QC.count()):
            item = self.form.CommandsSelected_QC.item(i)
            Order.append(item.data(Qt.ItemDataRole.UserRole))

        
        if len(Order) > 0:
            self.List_QuickAccessCommands = Order
            
        # Enable the apply button
        self.form.UpdateJson.setEnabled(True)
        
        self.CheckChanges()
        return

    # endregion

    # region - Exclude panels tab
    def on_ListCategory_EP_TextChanged(self):
        self.form.PanelsToExclude_EP.clear()

        # List to add the panels and prevent duplicates
        ShadowList = []

        for Toolbar in self.StringList_Toolbars:
            WorkbenchTitle = Toolbar[1]
            # Get the translated toolbar name
            if len(Toolbar) == 4:
                ToolbarTransLated = Toolbar[3]
            else:
                ToolbarTransLated = Toolbar[0]

            # check if there is data
            if (
                self.form.ListCategory_EP.currentData(Qt.ItemDataRole.UserRole)
                is not None
            ):
                if (
                    Toolbar[0].lower().startswith(self.form.SearchBar_EP.text().lower())
                    or self.form.SearchBar_EP.text() == ""
                ):
                    # If the workbench title matches are all is selected, continue
                    if (
                        WorkbenchTitle
                        == self.form.ListCategory_EP.currentData(
                            Qt.ItemDataRole.UserRole
                        )[2]
                        and self.form.ListCategory_EP.currentText() != "All"
                    ):
                        # check if the ToolbarItem is already in the listwidget with panels to exclude
                        IsInlist = False
                        for i in range(self.form.PanelsToExclude_EP.count()):
                            ToolbarItem = self.form.PanelsToExclude_EP.item(i)
                            if ToolbarItem.text() == ToolbarTransLated:
                                IsInlist = True

                        if IsInlist is False:
                            # check if the panel is already excluded.
                            for i in range(self.form.PanelsExcluded_EP.count()):
                                ToolbarItem = self.form.PanelsExcluded_EP.item(i)
                                if ToolbarItem.text() == ToolbarTransLated:
                                    IsInlist = True

                            if IsInlist is False:
                                ListWidgetItem = QListWidgetItem()
                                ListWidgetItem.setText(
                                    ToolbarTransLated.replace("&", "")
                                )
                                ListWidgetItem.setData(
                                    Qt.ItemDataRole.UserRole, Toolbar[0]
                                )

                                # Add the ListWidgetItem to the correct ListWidget
                                self.form.PanelsToExclude_EP.addItem(ListWidgetItem)
                    if (
                        WorkbenchTitle
                        == self.form.ListCategory_EP.currentData(
                            Qt.ItemDataRole.UserRole
                        )[2]
                        or self.form.ListCategory_EP.currentText() == "All"
                    ):
                        # check if the panel is already excluded.
                        IsInlist = False
                        for i in range(self.form.PanelsExcluded_EP.count()):
                            ToolbarItem = self.form.PanelsExcluded_EP.item(i)
                            if ToolbarItem.text() == ToolbarTransLated:
                                IsInlist = True

                        if IsInlist is False:
                            ListWidgetItem = QListWidgetItem()
                            ListWidgetItem.setText(ToolbarTransLated.replace("&", ""))
                            ListWidgetItem.setData(Qt.ItemDataRole.UserRole, Toolbar[0])

                            # Add the ListWidgetItem to the correct ListWidget
                            self.form.PanelsToExclude_EP.addItem(ListWidgetItem)

                ShadowList.append(ToolbarTransLated)

    def on_SearchBar_EP_TextChanged(self):
        self.form.PanelsToExclude_EP.clear()

        # List to add the panels and prevent duplicates
        ShadowList = []

        for Toolbar in self.StringList_Toolbars:
            WorkbenchTitle = Toolbar[1]
            # Get the translated toolbar name
            if len(Toolbar) == 4:
                ToolbarTransLated = Toolbar[3]
            else:
                ToolbarTransLated = Toolbar[0]

            if (
                Toolbar[0].lower().startswith(self.form.SearchBar_EP.text().lower())
                or self.form.SearchBar_EP.text() == ""
            ):
                if (
                    WorkbenchTitle
                    == self.form.ListCategory_EP.currentData(Qt.ItemDataRole.UserRole)[
                        2
                    ]
                    or self.form.ListCategory_EP.currentText() == "All"
                ):
                    ListWidgetItem = QListWidgetItem()
                    ListWidgetItem.setText(ToolbarTransLated.replace("&", ""))
                    ListWidgetItem.setData(Qt.ItemDataRole.UserRole, Toolbar[0])

                    # check if the ToolbarItem is already in the listwidget with panels to exclude
                    IsInlist = False
                    for i in range(self.form.PanelsToExclude_EP.count()):
                        ToolbarItem = self.form.PanelsToExclude_EP.item(i)
                        if ToolbarItem.text() == ToolbarTransLated:
                            IsInlist = True

                    if IsInlist is False:
                        # check if the panel is already excluded.
                        for i in range(self.form.PanelsExcluded_EP.count()):
                            ToolbarItem = self.form.PanelsExcluded_EP.item(i)
                            if ToolbarItem.text() == ToolbarTransLated:
                                IsInlist = True

                        if IsInlist is False:
                            # Add the ListWidgetItem to the correct ListWidget
                            self.form.PanelsToExclude_EP.addItem(ListWidgetItem)

                ShadowList.append(ToolbarTransLated)
        return

    def on_AddToolbar_EP_clicked(self):
        self.AddItem(
            SourceWidget=self.form.PanelsToExclude_EP,
            DestinationWidget=self.form.PanelsExcluded_EP,
        )

        # Enable the apply button
        self.form.UpdateJson.setEnabled(True)

        return

    def on_RemoveToolbar_EP_clicked(self):
        self.AddItem(
            SourceWidget=self.form.PanelsExcluded_EP,
            DestinationWidget=self.form.PanelsToExclude_EP,
        )

        # Enable the apply button
        self.form.UpdateJson.setEnabled(True)

        return

    # endregion

    # region - Include workbench tab
    def on_AddWorkbench_IW_clicked(self):
        self.AddItem(
            SourceWidget=self.form.WorkbenchesAvailable_IW,
            DestinationWidget=self.form.WorkbenchesSelected_IW,
        )

        # Enable the apply button
        self.form.UpdateJson.setEnabled(True)

        return

    def on_RemoveWorkbench_IW_clicked(self):
        self.AddItem(
            SourceWidget=self.form.WorkbenchesSelected_IW,
            DestinationWidget=self.form.WorkbenchesAvailable_IW,
        )

        # Enable the apply button
        self.form.UpdateJson.setEnabled(True)

        return
    
    def on_MoveUpWorkbench_IW_clicked(self):
        self.MoveItem(ListWidget=self.form.WorkbenchesSelected_IW, Up=True)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return
    
    def on_MoveDownWorkbench_IW_clicked(self):
        self.MoveItem(ListWidget=self.form.WorkbenchesSelected_IW, Up=False)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    # endregion

    # region - Combine panels tab
    def on_WorkbenchList_CP__activated(
        self, setCustomToolbarSelector_CP: bool = False, CurrentText=""
    ):
        # Set the workbench name.
        WorkBenchName = ""
        WorkBenchTitle = ""
        try:
            WorkBenchName = self.form.WorkbenchList_CP.currentData(
                Qt.ItemDataRole.UserRole
            )[0]
            WorkBenchTitle = self.form.WorkbenchList_CP.currentData(
                Qt.ItemDataRole.UserRole
            )[2]
        except Exception:
            pass

        # If there is no workbench, return
        if WorkBenchName == "":
            return

        # Get the toolbars of the workbench
        wbToolbars = self.returnWorkBenchToolbars(WorkBenchName)
        # Get all the custom toolbars from the toolbar layout
        CustomToolbars = self.List_ReturnCustomToolbars()
        for CustomToolbar in CustomToolbars:
            if CustomToolbar[1] == WorkBenchTitle:
                wbToolbars.append(CustomToolbar[0])
        # Get the global custom toolbars
        CustomToolbars = self.Dict_ReturnCustomToolbars_Global()
        for CustomToolbar in CustomToolbars:
            wbToolbars.append(CustomToolbar)
        # Get the custom panels
        CustomPanel = self.List_ReturnCustomPanel(self.Dict_CustomToolbars, WorkBenchName=WorkBenchName)
        for CustomToolbar in CustomPanel:
            if CustomToolbar[1] == WorkBenchTitle:
                wbToolbars.append(CustomToolbar[0])

        # Clear the listwidget before filling it
        self.form.PanelAvailable_CP.clear()
        # Sort the toolbar list
        wbToolbars = self.SortedPanelList(wbToolbars, WorkBenchName)

        # Go through the toolbars and check if they must be ignored.
        shadowList = []
        for Toolbar in wbToolbars:
            IsIgnored = False
            for IgnoredToolbar in self.List_IgnoredToolbars:
                if Toolbar == IgnoredToolbar:
                    IsIgnored = True

            # If the are not to be ignored, add them to the listwidget
            if IsIgnored is False and Toolbar != "" and Toolbar not in shadowList:
                ToolbarTransLated = Toolbar
                # Get the translated toolbar name
                for ToolBarItem in self.StringList_Toolbars:
                    if ToolBarItem[0] == Toolbar:
                        if len(ToolBarItem) == 4:
                            ToolbarTransLated = ToolBarItem[3]
                        else:
                            ToolbarTransLated = ToolBarItem[0]
                # If it is a custom toolbar, remove the suffix
                ToolbarTransLated = ToolbarTransLated.replace("_custom", "").replace("_newPanel", "")
                
                # Check if an alternative name is present in the dict
                if ("workbenches" in self.Dict_RibbonCommandPanel 
                and WorkBenchName in self.Dict_RibbonCommandPanel["workbenches"] 
                and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]
                ):
                    for Toolbar_2 in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]:
                        if Toolbar == Toolbar_2:
                            if "title" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar_2]:
                                ToolbarTransLated = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar_2]["title"]
                
                # Remove possible workbench names from the titles
                title = ToolbarTransLated
                if (
                    "_custom" not in title
                    and "_global" not in title
                    and "_newPanel" not in title
                ):
                    List = [
                        WorkBenchName,
                        WorkBenchTitle,
                        WorkBenchTitle.replace(" ", ""),
                    ]
                    for Name in List:                          
                        ListDelimiters = [" - ", "-", "_"]
                        for delimiter in ListDelimiters:
                            if f"{delimiter}{Name}" in title:
                                title = title.replace(f"{delimiter}{Name}", "")
                            elif f"{Name}{delimiter}" in title:
                                title = title.replace(f"{Name}{delimiter}", "")
                        if Name in title and Name != title:                        
                            title = title.replace(Name, "")
                        if title[:1] == " ":
                            title = title[1:]
                # remove any suffix from the panel title
                if title.endswith("_custom"):
                    title = title.replace("_custom", "")
                if title.endswith("_global"):
                    title = title.replace("_global", "")
                if title.endswith("_newPanel"):
                    title = title.replace("_newPanel", "")
                    
                ListWidgetItem = QListWidgetItem()
                ListWidgetItem.setText(title.replace("&", ""))
                ListWidgetItem.setData(Qt.ItemDataRole.UserRole, Toolbar)
                self.form.PanelAvailable_CP.addItem(ListWidgetItem)

                if setCustomToolbarSelector_CP is True:
                    self.form.CustomToolbarSelector_CP.setCurrentText(
                        translate("FreeCAD Ribbon", "New")
                    )
                    self.form.CustomToolbarSelector_CP.setItemData(
                        0, "new", Qt.ItemDataRole.UserRole
                    )

                if CurrentText != "":
                    self.form.WorkbenchList_CP.setCurrentText(CurrentText)

            shadowList.append(Toolbar)
            self.form.PanelSelected_CP.clear()
        return

    def on_MoveUpPanelCommand_CP_clicked(self):
        self.MoveItem(ListWidget=self.form.PanelSelected_CP, Up=True)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveDownPanelCommand_CP_clicked(self):
        self.MoveItem(ListWidget=self.form.PanelSelected_CP, Up=False)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_AddPanel_CP_clicked(self):
        SelectedToolbars = self.form.PanelAvailable_CP.selectedItems()

        # Set the workbench name.
        WorkbenchName = self.form.WorkbenchList_CP.currentData(
            Qt.ItemDataRole.UserRole
        )[0]

        # Get the dict with the toolbars of this workbench
        ToolbarItems = self.returnToolbarCommands(WorkbenchName)
        # Get the custom toolbars from each installed workbench
        CustomCommands = self.Dict_ReturnCustomToolbars(WorkbenchName)
        ToolbarItems.update(CustomCommands)
        # Get the global custom toolbars
        CustomCommands = self.Dict_ReturnCustomToolbars_Global()
        ToolbarItems.update(CustomCommands)
        # Get the macro commands
        ToolbarItems.update(self.ReturnMacroButtons(ToolbarItems))
        
        for key, value in list(ToolbarItems.items()):
            # Go through the selected items, if they mach continue
            for i in range(len(SelectedToolbars)):
                toolbar = SelectedToolbars[i].data(Qt.ItemDataRole.UserRole)
                if key == toolbar:
                    for j in range(len(value)):
                        CommandName = value[j]
                        # get the icon for this command if there isn't one, leave it None
                        Icon = QIcon()
                        Icon = self.ReturnCommandIcon(CommandName)
                        MenuName = ""
                        
                        for ToolbarCommand in self.List_Commands:
                            if ToolbarCommand[0] == CommandName or ToolbarCommand[2] == CommandName:
                                # Get the command
                                MenuName = ToolbarCommand[4].replace("&", "")
                                
                        if CommandName.startswith("Std_Macro"):
                            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
                            if CommandName in preferences.GetGroups():
                                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{CommandName}")
                                
                                pixMap = preferences.GetString("Pixmap")
                                Icon = self.ReturnCommandIcon(pixMap)
                                if Icon is None or (Icon is not None and Icon.isNull()):                                                
                                    Icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))
                                
                                MenuName = preferences.GetString("Menu")

                        # Define a new ListWidgetItem.
                        ListWidgetItem = QListWidgetItem()
                        ListWidgetItem.setText(
                            StandardFunctions.TranslationsMapping(
                                WorkbenchName, MenuName
                            )
                        )
                        if Icon is not None:
                            ListWidgetItem.setIcon(Icon)
                        ListWidgetItem.setData(
                            Qt.ItemDataRole.UserRole, [key, CommandName]
                        )  # add here the toolbar name as hidden data

                        IsInList = False
                        for k in range(self.form.PanelSelected_CP.count()):
                            if (
                                self.form.PanelSelected_CP.item(k).text()
                                == ListWidgetItem.text()
                            ):
                                IsInList = True

                        if IsInList is False:
                            self.form.PanelSelected_CP.addItem(ListWidgetItem)
        
        # Update the panel lists
        self.LoadPanels                         

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_AddCustomPanel_CP_clicked(self):
        # define the suffix
        Suffix = "_custom"
        CustomPanelTitle = ""
        if self.form.PanelName_CP.text() != "":
            CustomPanelTitle = self.form.PanelName_CP.text()
        if self.form.PanelName_CP.text() == "":
            StandardFunctions.Mbox(
                translate("FreeCAD Ribbon", "Enter a name for your panel first!"),
                "",
                0,
                "Warning",
            )
            return

        if self.form.PanelSelected_CP.count() == 0:
            self.form.hide()
            StandardFunctions.Mbox(
                translate("FreeCAD Ribbon", "Add at least one panel first!"),
                "",
                0,
                "Warning",
            )
            self.form.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)
            self.form.show()
            return

        WorkBenchName = self.form.WorkbenchList_CP.currentData(
            Qt.ItemDataRole.UserRole
        )[0]
        WorkBenchTitle = self.form.WorkbenchList_CP.currentData(
            Qt.ItemDataRole.UserRole
        )[2]
        # Create item that defines the custom toolbar
        MenuName = ""
        for i in range(self.form.PanelSelected_CP.count()):
            ListWidgetItem = self.form.PanelSelected_CP.item(i)
            # if the translated menuname from the ListWidgetItem is equel to the MenuName from the command
            # Add the commandName to the list commandslist for this custom panel
            for CommandItem in self.List_Commands:
                if CommandItem[0] == ListWidgetItem.data(Qt.ItemDataRole.UserRole)[1]:
                    MenuName = CommandItem[2].replace("&", "")
                    # For FC 1.1.0, use commandnames instead of menu names
                    if StandardFunctions.checkFreeCADVersion(
                            Parameters.FreeCAD_Version["mainVersion"],
                            Parameters.FreeCAD_Version["subVersion"],
                            Parameters.FreeCAD_Version["patchVersion"],
                            Parameters.FreeCAD_Version["gitVersion"],
                        ) is True:
                        MenuName = CommandItem[0]

                    # Get the original toolbar
                    OriginalToolbar = ListWidgetItem.data(Qt.ItemDataRole.UserRole)[0]

                    # Create or modify the dict that will be entered
                    StandardFunctions.add_keys_nested_dict(
                        self.Dict_CustomToolbars,
                        [
                            "customToolbars",
                            WorkBenchName,
                            CustomPanelTitle + Suffix,
                            "commands",
                            MenuName,
                        ],
                    )

                    # Update the dict
                    self.Dict_CustomToolbars["customToolbars"][WorkBenchName][
                        CustomPanelTitle + Suffix
                    ]["commands"][MenuName] = OriginalToolbar

        # Check if the custom panel is selected in the Json file
        IsInList = False
        for j in range(self.form.CustomToolbarSelector_CP.count()):
            CustomToolbar = self.form.CustomToolbarSelector_CP.itemText(j)
            if CustomToolbar == f"{CustomPanelTitle}, {WorkBenchTitle}":
                IsInList = True

        # If the custom panel is not in the json file, add it to the QComboBox
        if IsInList is False:
            self.form.CustomToolbarSelector_CP.addItem(
                f"{CustomPanelTitle}, {WorkBenchTitle}"
            )

            # Set the Custom panel as current text for the QComboBox
            self.form.CustomToolbarSelector_CP.setCurrentText(
                f"{CustomPanelTitle}, {WorkBenchTitle}"
            )

            # Add the order of panels to the Json file
            ToolbarOrder = []
            for i2 in range(self.form.PanelOrder_RD.count()):
                ToolbarOrder.append(self.form.PanelOrder_RD.item(i2).data(Qt.ItemDataRole.UserRole))
            StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchName, "toolbars", "order"], endEmpty=True)
            self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"] = ToolbarOrder

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_CustomToolbarSelector_CP_activated(self):
        self.form.PanelSelected_CP.clear()

        # If the selected item is "new", clear the list widgets and exit
        if (self.form.CustomToolbarSelector_CP.currentData(Qt.ItemDataRole.UserRole) == "new"):
            self.form.PanelAvailable_CP.clear()
            self.form.PanelName_CP.clear()
            return

        # Get the current custom toolbar name
        CustomPanelTitle = ""
        WorkBenchTitle = ""
        if self.form.CustomToolbarSelector_CP.currentText() != "":
            CustomPanelTitle = (self.form.CustomToolbarSelector_CP.currentText().split(", ")[0] + "_custom")
            WorkBenchTitle = self.form.CustomToolbarSelector_CP.currentText().split(", ")[1]

            # Set the workbench selector to the workbench to which this custom toolbar belongs
            self.form.WorkbenchList_CP.setCurrentText(WorkBenchTitle)
            self.on_WorkbenchList_CP__activated(False, WorkBenchTitle)

            ShadowList = [] # Create a shadow list. To check if items are already existing.
            WorkBenchName = ""
            for WorkBench in self.Dict_CustomToolbars["customToolbars"]:
                for CustomToolbar in self.Dict_CustomToolbars["customToolbars"][WorkBench]:
                    if CustomToolbar == CustomPanelTitle:
                        WorkBenchName = WorkBench

                        # Get the commands and their original toolbar
                        for key, value in list(
                            self.Dict_CustomToolbars["customToolbars"][WorkBenchName][CustomPanelTitle]["commands"].items()):
                            for CommandItem in self.List_Commands:
                                # Check if the items is already there
                                # if not, continue
                                if not CommandItem[0] in ShadowList:
                                    MenuName_Command = CommandItem[0]
                                    if (MenuName_Command == key and CommandItem[3] == WorkBenchName):
                                        MenuName = (
                                            CommandItem[4]
                                            .replace("&", "")
                                            .replace("_custom", "")
                                        )

                                        # Define a new ListWidgetItem.
                                        ListWidgetItem = QListWidgetItem()
                                        ListWidgetItem.setText(MenuName)
                                        ListWidgetItem.setData(Qt.ItemDataRole.UserRole, [value,CommandItem[0]])
                                        Icon = QIcon()
                                        Icon = self.ReturnCommandIcon(CommandItem[0])
                                        
                                        if Icon is not None:
                                            ListWidgetItem.setIcon(Icon)

                                        if ListWidgetItem.text() != "":
                                            self.form.PanelSelected_CP.addItem(ListWidgetItem)

                                        # Add the command to the shadow list
                                        ShadowList.append(CommandItem[0])

            self.form.PanelName_CP.setText(CustomPanelTitle.split("_")[0])

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
        else:
            return

        return

    def on_RemovePanel_CP_clicked(self):
        # Get the current custom toolbar name
        CustomPanelTitle = ""
        WorkBenchTitle = ""
        if (
            self.form.CustomToolbarSelector_CP.currentText() != ""
            or self.form.CustomToolbarSelector_CP.currentText() != "New"
        ):
            CustomPanelTitle = (
                self.form.CustomToolbarSelector_CP.currentText().split(", ")[0]
                + "_custom"
            )
            WorkBenchTitle = self.form.CustomToolbarSelector_CP.currentText().split(
                ", "
            )[1]
        else:
            return

        WorkBenchName = ""
        for WorkBench in self.List_Workbenches:
            if WorkBench[2] == WorkBenchTitle:
                WorkBenchName = WorkBench[0]
                try:
                    for key, value in self.Dict_CustomToolbars["customToolbars"][WorkBenchName].items():
                        if key == CustomPanelTitle:
                            # remove the custom toolbar from the combobox
                            for i in range(self.form.CustomToolbarSelector_CP.count()):
                                if self.form.CustomToolbarSelector_CP.itemText(i).split(", ")[0]== key:
                                    if (
                                        self.form.CustomToolbarSelector_CP.itemText(i).split(", ")[1] == WorkBenchTitle
                                        and self.form.CustomToolbarSelector_CP.itemText(i).split(", ")[1] != ""
                                    ):
                                        self.form.CustomToolbarSelector_CP.removeItem(i)
                                        self.form.CustomToolbarSelector_CP.setCurrentText(self.form.CustomToolbarSelector_CP.itemText(i - 1))

                            orderList: list = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"]
                            if key in orderList:
                                orderList.remove(key)

                            # remove the custom toolbar also from the workbenches dict
                            del self.Dict_CustomToolbars["customToolbars"][WorkBenchName][key]
                            if key in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]:
                                del self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][key]

                            # update the order list
                            self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName][
                                "order"
                            ] = orderList

                            # Enable the apply button
                            if self.CheckChanges() is True:
                                self.form.UpdateJson.setEnabled(True)

                            # Set the current text to new
                            self.form.CustomToolbarSelector_CP.setCurrentText("New")

                            if (
                                self.form.CustomToolbarSelector_CP.currentText()
                                == "New"
                            ):
                                self.form.PanelSelected_CP.clear()
                                self.form.PanelName_CP.clear()

                            return
                except Exception as e:
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
        return

    # endregion

    # region - Create new panels tab
    def on_AddCustomToolbar_NP_clicked(self):
        # define the suffix
        Suffix = "_newPanel"

        # Set the workbench name.
        WorkBenchName = ""
        WorkBenchTitle = ""
        if self.form.WorkbenchList_NP.currentText() == "Global":
            WorkBenchName = "Global"
            WorkBenchTitle = "Global"
        else:
            WorkBenchName = self.form.WorkbenchList_NP.currentData(Qt.ItemDataRole.UserRole)[0]
            WorkBenchTitle = self.form.WorkbenchList_NP.currentData(Qt.ItemDataRole.UserRole)[2]

        # If there is no workbench, return
        if WorkBenchName == "":
            return

        NewPanelTitle = ""
        if self.form.PanelName_NP.text() != "":
            NewPanelTitle = self.form.PanelName_NP.text()
        if self.form.PanelName_NP.text() == "":
            StandardFunctions.Mbox(translate("FreeCAD Ribbon", "Enter a name for your panel first!"), "", 0, "Warning",)
            return

        # Define a list for the commands
        ListCommands = []
        for i in range(self.form.NewPanel_NP.count()):
            ListWidgetItem = self.form.NewPanel_NP.item(i)
            for CommandItem in self.List_Commands:
                if CommandItem[0] == ListWidgetItem.data(Qt.ItemDataRole.UserRole):
                    ListItem = [CommandItem[0], CommandItem[3]]
                    # if the commanditem is not yet in the list, add it.
                    IsInList = False
                    for Item in ListCommands:
                        if Item[0] == ListItem[0]:
                            IsInList = True
                    if IsInList is False:
                        ListCommands.append([CommandItem[0], CommandItem[3]])

        if len(ListCommands) > 0:
            # Create or modify the dict that will be entered
            StandardFunctions.add_keys_nested_dict(self.Dict_NewPanels, ["newPanels", WorkBenchName, NewPanelTitle + Suffix,],endEmpty=True)

            # Update the dict
            self.Dict_NewPanels["newPanels"][WorkBenchName][NewPanelTitle + Suffix] = ListCommands

            # Check if the custom panel is selected in the Json file
            IsInList = False
            for j in range(self.form.CustomToolbarSelector_NP.count()):
                NewPanel = self.form.CustomToolbarSelector_NP.itemText(j)
                if NewPanel == f"{NewPanelTitle}, {WorkBenchTitle}":
                    IsInList = True

            # If the custom panel is not in the json file, add it to the QComboBox
            if IsInList is False:
                self.form.CustomToolbarSelector_NP.addItem(f"{NewPanelTitle}, {WorkBenchTitle}")
                
            # Set the Custom panel as current text for the QComboBox
            self.form.CustomToolbarSelector_NP.setCurrentText(f"{NewPanelTitle}, {WorkBenchTitle}")

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
                
            # Update the panel lists
            self.LoadPanels()  
        return

    def on_RemovePanel_NP_clicked(self):
        # Get the current custom toolbar name
        NewPanelTitle = ""
        WorkBenchTitle = ""
        # define the suffix
        Suffix = "_newPanel"
        if (
            self.form.CustomToolbarSelector_NP.currentText() != ""
            and self.form.CustomToolbarSelector_NP.currentText() != "New"
        ):
            NewPanelTitle = self.form.CustomToolbarSelector_NP.currentText().split(", ")[0] + Suffix
            WorkBenchTitle = self.form.CustomToolbarSelector_NP.currentText().split(", ")[1]
        else:
            return

        WorkBenchName = ""
        for WorkBench in self.List_Workbenches:
            if WorkBench[2] == WorkBenchTitle or WorkBenchTitle == "Global":
                WorkBenchName = WorkBench[0]
                if WorkBenchTitle == "Global":
                    WorkBenchName = WorkBenchTitle
                try:
                    if WorkBenchName in self.Dict_NewPanels["newPanels"]:
                        for key, value in list(self.Dict_NewPanels["newPanels"][WorkBenchName].items()):
                            if key == NewPanelTitle:
                                # remove the custom toolbar from the combobox
                                for i in range(self.form.CustomToolbarSelector_NP.count()):
                                    if self.form.CustomToolbarSelector_NP.itemText(i).split(", ")[0] + Suffix == key:
                                        if (
                                            self.form.CustomToolbarSelector_NP.itemText(i).split(", ")[1]== WorkBenchTitle
                                            and self.form.CustomToolbarSelector_NP.itemText(i).split(", ")[1] != ""
                                        ):
                                            self.form.CustomToolbarSelector_NP.removeItem(i)
                                            self.form.CustomToolbarSelector_NP.setCurrentText(self.form.CustomToolbarSelector_NP.itemText(i - 1))

                                # remove the custom toolbar also from the workbenches dict
                                del self.Dict_NewPanels["newPanels"][WorkBenchName][key]
                                # If the workbench is not Global, remove it also from the workbench dict
                                if WorkBenchName != "Global":
                                    # Get the current orderlist
                                    orderList: list = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"]
                                    if key in orderList:
                                        orderList.remove(key)

                                    if key in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]:
                                        del self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][key]

                                    # update the order list
                                    self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["order"] = orderList

                                # Enable the apply button
                                if self.CheckChanges() is True:
                                    self.form.UpdateJson.setEnabled(True)

                                # Set the current text to new
                                self.form.CustomToolbarSelector_NP.setCurrentText("New")

                                if self.form.CustomToolbarSelector_NP.currentText() == "New":
                                    self.form.NewPanel_NP.clear()

                                return
                except Exception as e:
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')

        return

    def on_CustomToolbarSelector_NP_activated(self):
        self.form.NewPanel_NP.clear()

        # If the selected item is "new", clear the list widgets and exit
        if self.form.CustomToolbarSelector_NP.currentData(Qt.ItemDataRole.UserRole) == "new":
            self.form.PanelName_NP.clear()
            return

        # Get the current custom toolbar name
        NewPanelName = ""
        WorkBenchTitle = ""
        # define the suffix
        Suffix = "_newPanel"
        if self.form.CustomToolbarSelector_NP.currentText() != "":
            NewPanelName = self.form.CustomToolbarSelector_NP.currentText().split(", ")[0] + Suffix
            WorkBenchTitle = self.form.CustomToolbarSelector_NP.currentText().split(", ")[1]

            # Set the workbench selector to the workbench to which this custom toolbar belongs
            self.form.WorkbenchList_NP.setCurrentText(WorkBenchTitle)
            self.form.PanelName_NP.setText(NewPanelName.split("_")[0])

            ShadowList = []  # Create a shadow list. To check if items are already existing.
            WorkBenchName = ""
            for WorkBench in self.Dict_NewPanels["newPanels"]:
                for NewPanel in self.Dict_NewPanels["newPanels"][WorkBench]:
                    if NewPanel == NewPanelName:
                        WorkBenchName = WorkBench

                        # Get the commands and their original toolbar
                        for Command in self.Dict_NewPanels["newPanels"][WorkBenchName][NewPanelName]:
                            WorkBenchNameCMD = Command[1]
                            CommandName = Command[0]

                            # Check if the command is a dropdown button
                            if (
                                CommandName.endswith("_ddb")
                                and "dropdownButtons" in self.Dict_RibbonCommandPanel
                            ):
                                for (DropDownCommand, Commands) in self.Dict_RibbonCommandPanel["dropdownButtons"].items():
                                    MenuName = CommandName
                                    if CommandName == DropDownCommand:
                                        MenuName = CommandName.replace("_ddb", "")

                                    # Define a new ListWidgetItem.
                                    ListWidgetItem = QListWidgetItem()
                                    ListWidgetItem.setText(MenuName)
                                    ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
                                    Icon = QIcon()
                                    Icon = self.ReturnCommandIcon(CommandName)
                                    
                                    if Icon is not None:
                                        ListWidgetItem.setIcon(Icon)

                                    if ListWidgetItem.text() != "":
                                        self.form.NewPanel_NP.addItem(ListWidgetItem)
                            else:
                                # if not a drop down button check if the commandname is in the list of commands
                                for CommandItem in self.List_Commands:
                                    if (CommandItem[0] == CommandName and CommandItem[3] == WorkBenchNameCMD):
                                        MenuName = CommandItem[4].replace("&", "")
                                        
                                        # If the command is from an ignored workbench, skip it
                                        WorkBenchName = CommandItem[3]            
                                        WorkbenchTitle = ""
                                        try:
                                            WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText
                                        except Exception:
                                            pass
                                        if WorkBenchName in self.List_IgnoredWorkbenches or WorkbenchTitle in self.List_IgnoredWorkbenches:
                                            continue

                                        # Check if the items is already there
                                        # if not, continue
                                        if CommandName not in ShadowList:
                                            # Define a new ListWidgetItem.
                                            ListWidgetItem = QListWidgetItem()
                                            ListWidgetItem.setText(MenuName)
                                            ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
                                            Icon = QIcon()
                                            Icon = self.ReturnCommandIcon(CommandName)
                                            if Icon is not None:
                                                ListWidgetItem.setIcon(Icon)

                                            if ListWidgetItem.text() != "":
                                                self.form.NewPanel_NP.addItem(ListWidgetItem)

                                        # Add the command to the shadow list
                                        ShadowList.append(f"{CommandName}")

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
        else:
            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
                
            return
        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)
                
        return

    def on_ListCategory_NP_TextChanged(self):
        self.FilterCommands_ListCategory(
            self.form.CommandsAvailable_NP,
            self.form.ListCategory_NP,
            self.form.SearchBar_NP,
            False,
        )
        return

    def on_SearchBar_NP_TextChanged(self):
        self.FilterCommands_SearchBar(
            self.form.CommandsAvailable_NP,
            self.form.SearchBar_NP,
            self.form.NewPanel_NP,
            self.form.ListCategory_NP,
            False,
        )
        return

    def on_AddCommand_NP_clicked(self):
        self.AddItem(
            SourceWidget=self.form.CommandsAvailable_NP,
            DestinationWidget=self.form.NewPanel_NP,
        )

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_RemoveCommand_NP_clicked(self):
        self.AddItem(
            SourceWidget=self.form.NewPanel_NP,
            DestinationWidget=self.form.CommandsAvailable_NP,
            CheckIfInList=False,
        )

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveUpCommand_NP_clicked(self):
        self.MoveItem(ListWidget=self.form.NewPanel_NP, Up=True)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveDownCommand_NP_clicked(self):
        self.MoveItem(ListWidget=self.form.NewPanel_NP, Up=False)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    # endregion---------------------------------------------------------------------------------------

    # region - Create dropdown buttons tab
    def on_CreateControl_DDB_clicked(self):
        DropDownButton = []
        DropDownName = ""
        if self.form.ControlName_DDB.text() != "":
            DropDownName = self.form.ControlName_DDB.text()
        if self.form.ControlName_DDB.text() == "":
            StandardFunctions.Mbox(translate("FreeCAD Ribbon", "Enter a name for your dropdown button first!"), "", 0, "Warning")
            return
        IsInlist = False
        # If the dropdownbutton is already created, just return
        for Button in self.newDDBList:
            if DropDownName == Button:
                return

        Suffix = "_ddb"
        # Add all commands for the new dropdown button in a list
        for i in range(self.form.NewControl_DDB.count()):
            ListWidgetItem = self.form.NewControl_DDB.item(i)

            for CommandItem in self.List_Commands:
                if CommandItem[0] == ListWidgetItem.data(Qt.ItemDataRole.UserRole):
                    CommandName = CommandItem[0]
                    if CommandName is None:
                        continue
                
                    WorkBenchName = CommandItem[3]
                    IsInlist = False
                    for item in DropDownButton:
                        if item[0] == CommandName:
                            IsInlist = True
                    if IsInlist is False:
                        DropDownButton.append([CommandName, WorkBenchName])

            # Create or modify the dict that will be entered
            StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel,["dropdownButtons", DropDownName + Suffix,], endEmpty=True)

        # Update the dict
        self.Dict_RibbonCommandPanel["dropdownButtons"][DropDownName + Suffix] = DropDownButton

        # Add the dropdown button to the command list widgets
        FirstCommand = DropDownButton[0][0]
        Icon = QIcon()
        Icon = self.ReturnCommandIcon(FirstCommand)
        IconName = StandardFunctions.CommandInfoCorrections(FirstCommand)
        
        ListWidgetItem = QListWidgetItem()
        ListWidgetItem.setText(DropDownName)
        ListWidgetItem.setData(Qt.ItemDataRole.UserRole, DropDownName + Suffix)
        if Icon is not None:
            ListWidgetItem.setIcon(Icon)
            # Add the ListWidgetItem to the several listWidgets
            self.form.CommandsAvailable_QC.addItem(ListWidgetItem)
            self.form.CommandsAvailable_NP.addItem(ListWidgetItem.clone())
            self.form.CommandsAvailable_DDB.addItem(ListWidgetItem.clone())

            # Add the command to the list of commands
            self.List_Commands.append([DropDownName + Suffix, IconName, DropDownName, "General", DropDownName])

            # Add the drop down buttoon to the combobox
            self.form.CommandList_DDB.addItem(DropDownName)
            # make sure that no command is selected by default
            # to prevent accidental removal
            self.form.CommandList_DDB.setCurrentText("")
            # Add the command to the temporary list
            self.newDDBList.append(DropDownName)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_CommandList_DDB_activated(self):
        self.form.NewControl_DDB.clear()
        DropDownControl = self.form.CommandList_DDB.currentText() + "_ddb"

        if self.form.CommandList_DDB.currentData(Qt.ItemDataRole.UserRole) == "new":
            self.form.NewControl_DDB.clear()
            return

        # if the dropdown text is not empty, continue
        if DropDownControl != "" and "dropdownButtons" in self.Dict_RibbonCommandPanel:
            # Go through the dropdown buttons.
            for DropDownButton, Commands in list(self.Dict_RibbonCommandPanel["dropdownButtons"].items()):
                # If the DropDownButton is equal to the text in the combobox, go through its commands
                if DropDownButton == DropDownControl:
                    for CommandName in Commands:
                        for i in range(len(self.listWidgetItems_DDB)):
                            ListWidgetItem = self.listWidgetItems_DDB[i].clone()

                            # If the command is equal to one in the commandsavaialble listwidget,
                            # Move it to the listwidget for the dropdown button.
                            if (ListWidgetItem.data(Qt.ItemDataRole.UserRole) == CommandName[0]):
                                self.form.NewControl_DDB.addItem(ListWidgetItem.clone())
                                self.form.CommandsAvailable_DDB.removeItemWidget(ListWidgetItem)
                                # load the text as well
                                self.form.ControlName_DDB.setText(DropDownControl.split("_")[0])

        return

    def on_RemoveControl_DDB_clicked(self):
        DropDownControl = self.form.CommandList_DDB.currentText() + "_ddb"

        if DropDownControl != "" and "dropdownButtons" in self.Dict_RibbonCommandPanel:
            for DropDownButton, Commands in list(self.Dict_RibbonCommandPanel["dropdownButtons"].items()):
                if DropDownButton == DropDownControl:
                    # remove the custom toolbar also from the workbenches dict
                    del self.Dict_RibbonCommandPanel["dropdownButtons"][DropDownButton]

                    # remove the command from the quickaccess toolbar
                    newList = []
                    for item in self.List_QuickAccessCommands:
                        if item != DropDownControl:
                            newList.append(item)
                    self.Dict_RibbonCommandPanel["quickAccessCommands"] = newList

                    # remove the control from the combobox
                    for i in range(self.form.CommandList_DDB.count()):
                        if (self.form.CommandList_DDB.itemText(i) + "_ddb" == DropDownControl):
                            self.form.CommandList_DDB.removeItem(i)

                    # Set the current text to new
                    self.form.CommandList_DDB.setCurrentText("New")

                    if self.form.CommandList_DDB.currentText() == "New":
                        self.form.NewControl_DDB.clear()
                        self.form.ControlName_DDB.clear()

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)

        return

    def on_ListCategory_DDB_TextChanged(self):
        self.FilterCommands_ListCategory(
            self.form.CommandsAvailable_DDB,
            self.form.ListCategory_DDB,
            self.form.SearchBar_DDB,
            # True,
        )
        return

    def on_SearchBar_DDB_TextChanged(self):
        self.FilterCommands_SearchBar(
            self.form.CommandsAvailable_DDB,
            self.form.SearchBar_DDB,
            self.form.NewControl_DDB,
            self.form.ListCategory_DDB,
            # True,
        )
        return

    def on_AddCommand_DDB_clicked(self):
        Filter = [self.form.CommandList_DDB.currentText() + "_ddb"]
        self.AddItem(
            SourceWidget=self.form.CommandsAvailable_DDB,
            DestinationWidget=self.form.NewControl_DDB,
            ExcludedItems=Filter,
        )

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_RemoveCommand_DDB_clicked(self):
        self.AddItem(
            SourceWidget=self.form.NewControl_DDB,
            DestinationWidget=self.form.CommandsAvailable_DDB,
        )

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveUpCommand_DDB_clicked(self):
        self.MoveItem(ListWidget=self.form.NewControl_DDB, Up=True)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveDownCommand_DDB_clicked(self):
        self.MoveItem(ListWidget=self.form.NewControl_DDB, Up=False)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    # endregion---------------------------------------------------------------------------------------
  
    # region Macro commands --------------------------------------------------------------------------
    def LoadMacroButtons(self):
        preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
        ListMacroButtons = preferences.GetGroups()
        for MacroButton in ListMacroButtons:
            cmd = Gui.Command.get(MacroButton)
            name = cmd.getInfo()['name']
            menuText = cmd.getInfo()['menuText']
            pixMap = cmd.getInfo()['pixmap']
            self.AddMacroButtonToTable(menuText, pixMap, name)
            
            self.List_Commands.append([name,pixMap,menuText,"Macro",menuText])
        return
    
    def LoadMacroLists(self):
        MacroList = []
        MacroDirSystem = App.getUserMacroDir(True)        
        for root, dirs, files in os.walk(MacroDirSystem):
            for file in files:
                if file.lower().endswith("fcmacro"):
                    MacroList.append(os.path.join(MacroDirSystem, file))

        preferences = App.ParamGet("User parameter:BaseApp/Preferences/Macro/")
        MacroDirUser = preferences.GetString("MacroPath")
        if os.path.exists(MacroDirUser):
            for root, dirs, files in os.walk(MacroDirUser):
                for file in files:
                    if file.lower().endswith("fcmacro"):
                        MacroList.append(os.path.join(MacroDirUser, file))
        
        # Add an empty item
        self.form.SelectMacro.addItem("")
        # Add all macros to the dropdown
        for file in MacroList:
            fileName = os.path.basename(file)
            self.form.SelectMacro.addItem(fileName, file)
        # Set the empty item current
        self.form.SelectMacro.setCurrentText("")
        return

    def LoadMacroIcons(self):
        # Get the tableWidget
        TableWidget: QTableWidget = self.form.ListMacroButtons
        # Set the number of rows
        NoRows = 6
        TableWidget.setRowCount(NoRows)
        # Get a list of macro icons
        MacroIcons = []
        MacroDirSystem = App.getUserMacroDir(True)        
        for root, dirs, files in os.walk(MacroDirSystem):
            for file in files:
                listExtensions = [
                    "png",
                    "jpg",
                    "jpeg",
                    "svg"
                ]
                for extension in listExtensions:
                    if file.lower().endswith(extension):
                        pixMap = QPixmap(os.path.join(MacroDirSystem ,file))
                        icon = QIcon(pixMap)
                        MacroIcons.append([file, icon])
        # Set the amount of columns       
        NoColumns = round((len(self.List_Commands) + len(MacroIcons)) / NoRows)
        TableWidget.setColumnCount(NoColumns)
        TableWidget.setStyleSheet("""QToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }""")
        TableWidget.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        TableWidget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        # Create a shadowlist to store processed items
        shadowList_Commands = []        
        shadowList_Macros = []        
        for i1 in range(TableWidget.rowCount()):
            # Set the row height
            TableWidget.setRowHeight(i1, 32)
            for i2 in range(TableWidget.columnCount()):
                # # Set the column width
                TableWidget.setColumnWidth(i2, 32)
                
                # Get the icon based on the icon list
                icon = QIcon()
                for item in self.List_Commands:
                    # If not already in the shadow list, continue
                    if item[0] not in shadowList_Commands:
                        # Add the commandname to the shadow list, so that it will be skipped next time
                        shadowList_Commands.append(item[0])
                        # Get the icon. If the icon is not empty, add it to a button and at that butten to the QTableWidget
                        icon = self.ReturnCommandIcon(item[0])     
                        if icon is not None and not icon.isNull() and icon.pixmap(64,64).toImage().bytesPerLine() >= 256:
                            button = QToolButton()
                            button.setIcon(icon)
                            button.setToolTip(item[0])
                            button.setIconSize(QSize(TableWidget.columnWidth(i2), TableWidget.columnWidth(i2)))
                            button.setFixedSize(TableWidget.columnWidth(i2),TableWidget.rowHeight(i1))
                            button.clicked.connect(lambda e, x=icon, y=item[0]: self.TableCellButton_Clicked(x, y))
                            TableWidget.setCellWidget(i1, i2, button)
                            break
                        
                for item in MacroIcons:
                    if item[0] not in shadowList_Macros:
                        # Add the filename to the shadow list, so that it will be skipped next time
                        shadowList_Macros.append(item[0])
                        # Create a button with the icon
                        button = QToolButton()
                        icon = item[1]
                        button.setIcon(icon)
                        button.setToolTip(item[0])
                        button.setIconSize(QSize(TableWidget.columnWidth(i2), TableWidget.columnWidth(i2)))
                        button.setFixedSize(TableWidget.columnWidth(i2),TableWidget.rowHeight(i1))
                        button.clicked.connect(lambda e, x=icon, y=item[0]: self.TableCellButton_Clicked(x, y))
                        TableWidget.setCellWidget(i1, i2, button)
                        break
                    
        # Hide empty rows
        for i1 in range(TableWidget.rowCount()):
            # Asume that the row is empty
            emptyRow = True
            # Go through the cells in the row.
            for i2 in range(TableWidget.columnCount()):
                # Get the cell widget. When the cell widget is not none,
                # the row is not empty and remains visible. 
                # This way, only complete empty rows will be hidden 
                widget = TableWidget.cellWidget(i1, i2)
                if widget is not None:
                    emptyRow = False
            if emptyRow is True:
                TableWidget.hideRow(i1)
        
        # Adjust the height of the table  
        TableWidget.setFixedHeight(TableWidget.rowHeight(1)*(TableWidget.rowCount()) + TableWidget.autoScrollMargin())

        return
    
    def TableCellButton_Clicked(self, icon, commandName):
        self.form.SelectIcon.setIcon(icon)
        TableWidget: QTableWidget = self.form.ListMacroButtons
        self.form.SelectIcon.setIconSize(QSize(TableWidget.columnWidth(0), TableWidget.columnWidth(0)))
        self.form.SelectIcon.setObjectName(commandName)
        return
        
    def addMacroButton(self):
        if self.isLoaded:
            # Get the filled in data
            MacroFile = self.form.SelectMacro.currentText()
            MenuText = self.form.SetMenuText.text()
            ToolTip = self.form.SetToolTip.text()
            StatusText = self.form.SetStatusText.text()
            WhatIsThis = self.form.SetWhatIsThis.text()
            ShortCut = self.form.SetShortcut.text()
            Pixmap = self.form.SelectIcon.objectName()
            
            if MenuText == "":
                StandardFunctions.Mbox(text=translate("FreeCAD Ribbon", "Specify the menu text first"), style=0, IconType="Warning")
                return
            if MacroFile == "":
                StandardFunctions.Mbox(text=translate("FreeCAD Ribbon", "Select a macro first"), style=0, IconType="Warning")
                return
            if Pixmap == "":
                StandardFunctions.Mbox(text=translate("FreeCAD Ribbon", "Select an icon first"), style=0, IconType="Warning")
                return
            
            # if present get the command
            currentRow = self.form.MacroList.currentRow()
            macroButton = ""
            if self.form.MacroList.currentItem() != None:
                macroButton = self.form.MacroList.currentItem().data(Qt.ItemDataRole.UserRole)
            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{macroButton}")
            # if MenuText != preferences.GetString("Menu"):
            if MacroFile != preferences.GetString("Script") or macroButton == "":
                # Create a custom command with FreeCAD
                macroButton = Gui.Command.createCustomCommand(
                    macroFile=MacroFile,
                    menuText=MenuText,
                    toolTip=ToolTip,
                    statusTip=StatusText,
                    whatsThis=WhatIsThis,
                    shortcut=ShortCut,
                    pixmap=Pixmap
                )
                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{macroButton}")
                # Add the command to the listWidgets so that they can be added to the ribbon right away
                self.AddMacroButtonToTable(MenuText, Pixmap, macroButton)
            else:
                self.UpdateMacroButtonTable(currentRow, MenuText, Pixmap, macroButton)
                
            # Store the custom command so that the command is usable and present in FreeCAD's customize menu            
            preferences.SetString("Menu", MenuText)
            preferences.SetString("Tooltip", ToolTip)
            preferences.SetString("Statustip", StatusText)
            preferences.SetString("WhatsThis", WhatIsThis)
            preferences.SetString("Accel", ShortCut)
            preferences.SetString("Pixmap", Pixmap)
            preferences.SetBool("System", False)
            preferences.SetString("Script", MacroFile)

            # # update the Command list
            # isInList = False
            # for CommandItem in self.List_Commands:
            #     if CommandItem[0] == macroButton:
            #         CommandItem[1] = Pixmap
            #         CommandItem[2] = MenuText
            #         CommandItem[3] = "Macro"
            #         CommandItem[4] = MenuText
            #         isInList = True
                    
            # if isInList is False:
            #     self.List_Commands.append([macroButton,Pixmap,MenuText,"Macro",MenuText])
        return
        
    def AddMacroButtonToTable(self, Text, Pixmap, CommandName):
        # Get the data from the parameters   
        preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
        if CommandName in preferences.GetGroups():
            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{CommandName}")
        else:
            return
        
        # Create a listwidget item
        ListWidgetItem = QListWidgetItem()
        ListWidgetItem.setText(Text)
        # Set the icon
        icon = self.ReturnCommandIcon(Pixmap)
        if icon is None or (icon is not None and icon.isNull()):
            icon = QIcon()
            icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))
        if icon is not None and icon.isNull() is False:
            ListWidgetItem.setIcon(icon)
        ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
        ListWidgetItem.setToolTip(CommandName)
        
        # Add the listwidget item to the listwidgets
        self.form.MacroList.addItem(ListWidgetItem.clone())      
        command = Gui.Command.get(CommandName)
        if command is not None and len(command.getAction()) == 1:
            # Add the ListWidgetItem to the several listWidgets
            if not self.FindListWidgetItems(ListWidgetItem, self.form.CommandsAvailable_QC): 
                self.form.CommandsAvailable_QC.addItem(ListWidgetItem.clone())
            if not ListWidgetItem.clone() in self.listWidgetItems_QC:
                self.listWidgetItems_QC.append(ListWidgetItem.clone())
            if not self.FindListWidgetItems(ListWidgetItem, self.form.CommandsAvailable_NP): 
                self.form.CommandsAvailable_NP.addItem(ListWidgetItem.clone())
            if not ListWidgetItem.clone() in self.listWidgetItems_NP:
                self.listWidgetItems_NP.append(ListWidgetItem.clone())
            if not self.FindListWidgetItems(ListWidgetItem, self.form.CommandsAvailable_DDB): 
                self.form.CommandsAvailable_DDB.addItem(ListWidgetItem.clone())
            if not ListWidgetItem.clone() in self.listWidgetItems_DDB:    
                self.listWidgetItems_DDB.append(ListWidgetItem.clone())
        return
    
    def UpdateMacroButtonTable(self, row, Text, Pixmap, CommandName):
        # Get the data from the parameters   
        preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
        if CommandName in preferences.GetGroups():
            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{CommandName}")
        else:
            return
        
        # Get the listwidget item
        ListWidgetItem: QListWidgetItem = self.form.MacroList.item(row)
        ListWidgetItem.setText(Text)
        # Set the icon
        icon = self.ReturnCommandIcon(Pixmap)
        if icon is None or (icon is not None and icon.isNull()):
            icon = QIcon()
            icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))
        if icon is not None and icon.isNull() is False:
            ListWidgetItem.setIcon(icon)
        ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
        ListWidgetItem.setToolTip(CommandName)
        
        # Update the other listwidgets and their filter lists
        for i in range(self.form.CommandsAvailable_QC.count()):
            ListWidgetItem_QC: QListWidgetItem = self.form.CommandsAvailable_QC.item(i)
            if ListWidgetItem_QC.data(Qt.ItemDataRole.UserRole) == CommandName:
                ListWidgetItem_QC.setText(ListWidgetItem.text())
                ListWidgetItem_QC.setIcon(ListWidgetItem.icon())
                break
        for j in range(len(self.listWidgetItems_QC)):
            if self.listWidgetItems_QC[j].data(Qt.ItemDataRole.UserRole) == CommandName:
                self.listWidgetItems_QC[j].setText(ListWidgetItem.text())
                self.listWidgetItems_QC[j].setIcon(ListWidgetItem.icon())
                break
        for i in range(self.form.CommandsAvailable_NP.count()):
            ListWidgetItem_NP: QListWidgetItem = self.form.CommandsAvailable_NP.item(i)
            if ListWidgetItem_NP.data(Qt.ItemDataRole.UserRole) == CommandName:
                ListWidgetItem_NP.setText(ListWidgetItem.text())
                ListWidgetItem_NP.setIcon(ListWidgetItem.icon())
                break
        for j in range(len(self.listWidgetItems_NP)):
            if self.listWidgetItems_NP[j].data(Qt.ItemDataRole.UserRole) == CommandName:
                self.listWidgetItems_NP[j].setText(ListWidgetItem.text())
                self.listWidgetItems_NP[j].setIcon(ListWidgetItem.icon())
                break
        for i in range(self.form.CommandsAvailable_DDB.count()):
            ListWidgetItem_DDB: QListWidgetItem = self.form.CommandsAvailable_DDB.item(i)
            if ListWidgetItem_DDB.data(Qt.ItemDataRole.UserRole) == CommandName:
                self.form.CommandsAvailable_DDB.removeItemWidget(ListWidgetItem_DDB)
                self.form.CommandsAvailable_DDB.addItem(ListWidgetItem.clone())
                break
        for j in range(len(self.listWidgetItems_DDB)):
            if self.listWidgetItems_DDB[j].data(Qt.ItemDataRole.UserRole) == CommandName:
                self.listWidgetItems_DDB[j].setText(ListWidgetItem.text())
                self.listWidgetItems_DDB[j].setIcon(ListWidgetItem.icon())
                break
            
        # Update any button in the ribbon
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
        for category in RibbonBar.findChildren(RibbonCategory):
            for panel in category.findChildren(RibbonPanel):
                for button in panel.findChildren(CustomControls):
                    if button.objectName() == CommandName:
                        commandButton = button.findChild(QToolButton, "CommandButton")                        
                        commandButton.setIcon(icon)
                        label = button.findChild(QLabel)  
                        label.setText(Text)
        return
    
    def removeMacroButtons(self):
        if self.isLoaded:
            currentRow = self.form.MacroList.currentRow()
            macroButton = self.form.MacroList.currentItem().data(Qt.ItemDataRole.UserRole)
            
            # Remove the macrobutton from the parameters   
            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
            if macroButton in preferences.GetGroups():
                preferences.RemGroup(macroButton)
                App.saveParameter()
            
            # Update any button in the ribbon
            RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
            for category in RibbonBar.findChildren(RibbonCategory):
                for panel in category.findChildren(RibbonPanel):
                    for button in panel.findChildren(CustomControls):
                        if button.objectName() == macroButton:
                            button.close()
            
            # Remove the row frm the table
            self.form.MacroList.setRowHidden(currentRow, True)
            # Clear all fields
            self.form.SelectMacro.setCurrentText("")
            self.form.SetMenuText.clear()
            self.form.SetToolTip.clear()
            self.form.SetStatusText.clear()
            self.form.SetWhatIsThis.clear()
            self.form.SetShortcut.clear()
            self.form.SelectIcon.setIcon(QIcon())
        return
    
    def selectMacro(self):
        macro = self.form.SelectMacro.currentText()
        pixMap = ""
        pixMapPath = ""
        icon =None
        MacroDirSystem = App.getUserMacroDir(True)        
        for root, dirs, files in os.walk(MacroDirSystem):
            for file in files:
                listExtensions = [
                    "png",
                    "jpg",
                    "jpeg",
                    "svg"
                ]
                if file.split(".")[0].lower() in macro.lower() and file.endswith("manifest"):
                    Lines = []
                    with open(os.path.join(MacroDirSystem, file), "r") as textFile:
                        Lines = json.load(textFile)
                        for line in Lines:
                            if line.rsplit(".", 1)[1].lower() in listExtensions:
                                pixMap = QPixmap(line)
                                pixMapPath = line
                                icon = QIcon(pixMap)
                if icon is None:
                    if file.rsplit(".", 1)[0].lower() == macro.rsplit(".", 1)[0].lower() and file.rsplit(".", 1)[1].lower() in listExtensions:
                        pixMap = QPixmap(os.path.join(MacroDirSystem ,file))
                        pixMapPath = os.path.join(MacroDirSystem ,file)
                        icon = QIcon(pixMap)
        if icon is not None and icon.isNull() is False:
            self.form.SelectIcon.setIcon(icon)
            self.form.SelectIcon.setObjectName(pixMapPath)
        return
        
    def MacroListItem_clicked(self, e):
        if type(e) == QListWidgetItem and self.isLoaded:     
            # Get the data from the parameters   
            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
            if e.toolTip() in preferences.GetGroups():
                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{e.toolTip()}")
            else:
                return
            
            # Get the macro
            macro = preferences.GetString("Script")
            shortcut = preferences.GetString("Accel")
            toolTip = preferences.GetString("Tooltip")
            menuText = preferences.GetString("Menu")
            pixMap = preferences.GetString("Pixmap")
            statusTip = preferences.GetString("Statustip")
            whatsThis = preferences.GetString("WhatsThis")              
                        
            # Fill in the fields
            self.form.SelectMacro.setCurrentText(macro)
            self.form.SetMenuText.setText(menuText)
            self.form.SetToolTip.setText(toolTip)
            self.form.SetStatusText.setText(statusTip)
            self.form.SetWhatIsThis.setText(whatsThis)
            self.form.SetShortcut.setText(shortcut)
            # Set the icon
            pixMap = ""
            MacroDirSystem = App.getUserMacroDir(True)        
            for root, dirs, files in os.walk(MacroDirSystem):
                for file in files:
                    listExtensions = [
                            "png",
                            "jpg",
                            "jpeg",
                            "svg"
                        ]
                    if file.rsplit(".", 1)[0].lower() == macro.rsplit(".")[0].lower() and file.rsplit(".", 1)[1] in listExtensions:
                        pixMap = file                        
            icon = self.ReturnCommandIcon(e.data(Qt.ItemDataRole.UserRole), pixmap=pixMap)
            if icon is None or (icon is not None and icon.isNull()):
                icon = QIcon()
                pixMap = QPixmap(preferences.GetString("Pixmap"))
                icon.addPixmap(pixMap)
            if icon is not None and icon.isNull() is False:
                self.form.SelectIcon.setIcon(icon)
            # Get the tableWidget
            TableWidget: QTableWidget = self.form.ListMacroButtons
            self.form.SelectIcon.setIconSize(QSize(TableWidget.columnWidth(0), TableWidget.columnWidth(0)))
        return
    
    def BrowseMacroIcon(self):
        # Get the file with a dialog
        File = StandardFunctions.GetFileDialog(
            Filter="Pictures (*.png *.svg)",
            parent=self.form,
            DefaultPath=App.getUserMacroDir(True),
            SaveAs=False,
        )
        if File is not None and File != "" and os.path.isfile(File):
            icon = QIcon()
            pixMap = QPixmap(File)
            icon.addPixmap(pixMap)
            self.form.SelectIcon.setIcon(icon)
            TableWidget: QTableWidget = self.form.ListMacroButtons
            self.form.SelectIcon.setIconSize(QSize(TableWidget.columnWidth(0), TableWidget.columnWidth(0)))
            self.form.SelectIcon.setObjectName(File)
        return
    
    # endregion---------------------------------------------------------------------------------------

    # region - Ribbon design tab
    def on_WorkbenchList_RD__TextChanged(self):
        # Set the workbench name.
        WorkBenchName = ""
        WorkBenchTitle = ""
        try:
            WorkBenchName = self.form.WorkbenchList_RD.currentData(
                Qt.ItemDataRole.UserRole
            )[0]
            WorkBenchTitle = self.form.WorkbenchList_RD.currentData(
                Qt.ItemDataRole.UserRole
            )[2]
        except Exception:
            pass

        # If there is no workbench, return
        if WorkBenchName == "" or WorkBenchTitle == "":
            return

        # Get the toolbars of the workbench
        wbToolbars = []
        wbToolbars = self.returnWorkBenchToolbars(WorkBenchName)
        
        # Get all the custom toolbars from the toolbar layout
        CustomToolbars = self.List_ReturnCustomToolbars()
        for CustomToolbar in CustomToolbars:
            if CustomToolbar[1] == WorkBenchTitle:
                wbToolbars.append(CustomToolbar[0])
        
        # Get the global custom toolbars
        CustomToolbars = self.Dict_ReturnCustomToolbars_Global()
        for CustomToolbar in CustomToolbars:
            wbToolbars.append(CustomToolbar)
        
        # Get the custom panels
        CustomPanels = self.List_ReturnCustomPanel(
            DictPanels=self.Dict_CustomToolbars,
            WorkBenchName=WorkBenchName,
            PanelDict="customToolbars",
        )
        for CustomPanel in CustomPanels:
            if CustomPanel[1] == WorkBenchTitle:
                wbToolbars.append(CustomPanel[0])
        
        # Remove toolbars that are replaced by custom toolbars
        for CustomPanel in CustomPanels:
            Commands = self.Dict_CustomToolbars["customToolbars"][WorkBenchName][CustomPanel[0]]["commands"]
            for command, originalToolbar in Commands.items():                
                for toolbar in wbToolbars:
                    if toolbar.lower() == originalToolbar.lower():
                        wbToolbars.remove(toolbar)
        
        # Get the new panels
        NewPanels = self.List_AddNewPanel(self.Dict_NewPanels, WorkBenchName=WorkBenchName, PanelDict="newPanels")
        for Newpanel in NewPanels:
            if Newpanel[1] == WorkBenchTitle:
                wbToolbars.append(Newpanel[0])

        # Get the new panels
        NewPanels = self.List_AddNewPanel(self.Dict_NewPanels, WorkBenchName="Global", PanelDict="newPanels")        
        if Parameters.PREFERRED_VIEW != 3:
            for Newpanel in NewPanels:
                if Newpanel[1] == "Global":
                    PreferredToolbar = Parameters_Ribbon.Settings.GetIntSetting("Preferred_view")
                    if PreferredToolbar == 0:
                        if Newpanel[0] == "Individual views":
                            wbToolbars.append(Newpanel[0])
                    elif PreferredToolbar == 1:
                        if Newpanel[0] == "View":
                            wbToolbars.append(Newpanel[0])
                    elif PreferredToolbar == 2:
                        if Newpanel[0] == "Views - Ribbon":
                            wbToolbars.append(Newpanel[0])
                    else:
                        wbToolbars.append(Newpanel[0])
                        
        # Remove toolbars that are not in de ribbonStructure
        for wbToolbar in wbToolbars:
            isPresent = False
            for toolbar in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]: 
                if toolbar.lower() == wbToolbar.lower():
                    isPresent = True
            if isPresent is False:
                wbToolbars.remove(wbToolbar)

        # Get the order from the json file
        wbToolbars = self.SortedPanelList(wbToolbars, WorkBenchName)

        # Clear the listwidget before filling it
        self.form.PanelList_RD.clear()
        self.form.PanelOrder_RD.clear()

        # Go through the toolbars and check if they must be ignored.
        shadowList = []
        for Toolbar in wbToolbars:
            # If the view panels are disabled, skip it
            if (
                (Toolbar.lower() == str("Views - Ribbon_newPanel").lower()
                or Toolbar.lower() == str("Individual views").lower()
                or Toolbar == "Views - Ribbon"
                or Toolbar == "Views") 
                and Parameters.PREFERRED_VIEW == 3
            ):
                shadowList.append(Toolbar)
                shadowList.append("Views")
                continue
            
            IsIgnored = False
            for IgnoredToolbar in self.List_IgnoredToolbars:
                if Toolbar == IgnoredToolbar:
                    IsIgnored = True
            for IgnoredToolbar in self.List_IgnoredToolbars_internal:
                if Toolbar == IgnoredToolbar:
                    IsIgnored = True

            # Get the translated toolbar name
            ToolbarTransLated = Toolbar
            for ToolBarItem in self.StringList_Toolbars:
                if ToolBarItem[0] == Toolbar and ToolBarItem[2] == WorkBenchName:
                    if len(ToolBarItem) == 4:
                        ToolbarTransLated = ToolBarItem[3]
            
            # Check if an alternative name is present in the dict
            if ("workbenches" in self.Dict_RibbonCommandPanel 
            and WorkBenchName in self.Dict_RibbonCommandPanel["workbenches"] 
            and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]
            ):
                for Toolbar_2 in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]:
                    if Toolbar == Toolbar_2:
                        if "title" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar_2]:
                            ToolbarTransLated = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar_2]["title"]
                        
            # Remove possible workbench names from the titles
            title = ToolbarTransLated
            # Change the name of the view panels to "View"
            if (
                title.lower() == str("Views - Ribbon_newPanel").lower()
                or title.lower() == str("Individual views").lower()
            ):
                title = "Views"
            
            if (
                "_custom" not in title
                and "_global" not in title
                and "_newPanel" not in title
            ):
                List = [
                    WorkBenchName,
                    WorkBenchTitle,
                    WorkBenchTitle.replace(" ", ""),
                ]
                for Name in List:                          
                    ListDelimiters = [" - ", "-", "_"]
                    for delimiter in ListDelimiters:
                        if f"{delimiter}{Name}" in title:
                            title = title.replace(f"{delimiter}{Name}", "")
                        elif f"{Name}{delimiter}" in title:
                            title = title.replace(f"{Name}{delimiter}", "")
                    if Name in title and Name != title:                        
                        title = title.replace(Name, "")
                    if title[:1] == " ":
                        title = title[1:]
            if (
                "_custom" in title
                or "_global" in title
                or "_newPanel" in title
            ):
                title = title.split("_")[0]
                
            # If the are not to be ignored, add them to the listwidget
            if IsIgnored is False:
                if Toolbar != "" and not Toolbar in shadowList:
                    self.form.PanelList_RD.addItem(
                        ToolbarTransLated,
                        Toolbar,
                    )
                    # Define a new ListWidgetItem.
                    ListWidgetItem = QListWidgetItem()
                    ListWidgetItem.setText(title)
                    ListWidgetItem.setData(Qt.ItemDataRole.UserRole, Toolbar)
                    self.form.PanelOrder_RD.addItem(ListWidgetItem)
                    shadowList.append(Toolbar)

        # Update the combobox PanelList_RD
        self.form.PanelOrder_RD.item(0).setSelected(True)
        # Get the toolbar name
        Toolbar = ""
        if Toolbar == "":
            if self.form.PanelOrder_RD.currentIndex().row() <= 0:
                i = self.form.PanelOrder_RD.currentIndex().row()
                if  i < 0 or self.form.PanelOrder_RD.currentIndex() is None:
                    self.form.PanelOrder_RD.setCurrentRow(0)
                    Toolbar = self.form.PanelOrder_RD.currentItem().data(Qt.ItemDataRole.UserRole) 
        self.on_PanelList_RD__TextChanged(Toolbar) # Use the counter to load the correct toolbar
        return

    def on_PanelList_RD__TextChanged(self, Toolbar = ""):
        if "workbenches" in self.Dict_RibbonCommandPanel:
            # Clear the table
            self.form.CommandTable_RD.setRowCount(0)

            # Create the row in the table
            # add a row to the table widget
            FirstItem = QTableWidgetItem()
            FirstItem.setText("All")
            self.form.CommandTable_RD.insertRow(self.form.CommandTable_RD.rowCount())

            # Get the last rownumber and set this row with the CommandTable_RDItem
            RowNumber = 0
            # update the data
            FirstItem.setData(Qt.ItemDataRole.UserRole, "All")

            # Add the first cell with the table widget
            self.form.CommandTable_RD.setItem(RowNumber, 0, FirstItem)

            # Create the second cell and set the checkstate according the checkstate as defined earlier
            Icon_small = QTableWidgetItem()
            Icon_small.setText("")
            Icon_small.setCheckState(Qt.CheckState.Unchecked)
            self.form.CommandTable_RD.setItem(RowNumber, 1, Icon_small)

            # Create the third cell and set the checkstate according the checkstate as defined earlier
            Icon_medium = QTableWidgetItem()
            Icon_medium.setText("")
            Icon_medium.setCheckState(Qt.CheckState.Unchecked)
            self.form.CommandTable_RD.setItem(RowNumber, 2, Icon_medium)

            # Create the fourth cell and set the checkstate according the checkstate as defined earlier
            Icon_large = QTableWidgetItem()
            Icon_large.setText("")
            Icon_large.setCheckState(Qt.CheckState.Unchecked)
            self.form.CommandTable_RD.setItem(RowNumber, 3, Icon_large)

            # Create the last cell and set the checkstaat according the checkstate as defined earlier
            Enabled_item = QTableWidgetItem()
            Enabled_item.setText("")
            Enabled_item.setCheckState(Qt.CheckState.Checked)
            self.form.CommandTable_RD.setItem(RowNumber, 4, Enabled_item)

            # # Add the first cell with the table widget
            # self.form.CommandTable_RD.setItem(RowNumber, 0, CommandTable_RDItem)

            ShadowList = (
                []
            )  # Create a shadow list. To check if items are already existing.

            # Get the correct workbench name
            WorkBenchName = self.form.WorkbenchList_RD.currentData(
                Qt.ItemDataRole.UserRole
            )[0]

            # Get the toolbar name
            if Toolbar == "":
                if self.form.PanelOrder_RD.currentItem() is not None:
                    Toolbar = self.form.PanelOrder_RD.currentItem().data(Qt.ItemDataRole.UserRole)
                else:
                    return
                
            if (Parameters.PREFERRED_VIEW == 3 and 
                (Toolbar == "Views - Ribbon_newPanel"
                or Toolbar == "Individual views"
                or Toolbar == "Views - Ribbon"
                or Toolbar == "Views")
            ):
                return
            
            # Copy the workbench Toolbars
            ToolbarItems = self.returnToolbarCommands(WorkBenchName)
            # Get the custom toolbars from each installed workbench
            CustomCommands = self.Dict_ReturnCustomToolbars(WorkBenchName)
            ToolbarItems.update(CustomCommands)
            # Get the custom toolbars from global
            CustomCommands = self.Dict_ReturnCustomToolbars_Global()
            ToolbarItems.update(CustomCommands)
            # Get the commands from the custom commands
            CustomPanelCommands = self.Dict_AddCustomPanel(
                DictPanels=self.Dict_CustomToolbars,
                WorkBenchName=WorkBenchName,
                PanelDict="customToolbars",
            )
            ToolbarItems.update(CustomPanelCommands)
            # Get the commands from the custom commands
            NewPanelCommands = self.Dict_AddNewPanel(
                DictPanels=self.Dict_NewPanels,
                WorkBenchName=WorkBenchName,
                PanelDict="newPanels",
            )
            ToolbarItems.update(NewPanelCommands)
            NewPanelCommands = self.Dict_AddNewPanel(
                DictPanels=self.Dict_NewPanels,
                WorkBenchName="Global",
                PanelDict="newPanels",
            )
            ToolbarItems.update(NewPanelCommands)
            ToolbarItems.update(self.ReturnMacroButtons(ToolbarItems))

            # Get the commands in this toolbar
            ToolbarCommands = []
            for ToolbarItem in ToolbarItems:
                if ToolbarItem == Toolbar:
                    ToolbarCommands = ToolbarItems[ToolbarItem]

            # add separators to the command list.
            index = 0
            if WorkBenchName in self.Dict_RibbonCommandPanel["workbenches"]:
                if (
                    Toolbar != ""
                    and Toolbar
                    in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]
                ):
                    if "order" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]:
                        for j in range(len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["order"])):
                            if "separator" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["order"][j].lower():
                                Separator = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["order"][j]
                                if Separator not in ToolbarCommands:
                                    ToolbarCommands.insert(j + index, Separator)
                                    index = index + 1

            # Sort the Toolbarcommands according the sorted list
            def SortCommands(item):
                try:
                    if "separator" not in item.lower():
                        if (
                            StandardFunctions.checkFreeCADVersion(
                                Parameters.FreeCAD_Version["mainVersion"],
                                Parameters.FreeCAD_Version["subVersion"],
                                Parameters.FreeCAD_Version["patchVersion"],
                                Parameters.FreeCAD_Version["gitVersion"],
                            )
                            is False
                        ):
                            MenuName = CommandInfoCorrections(item)["menuText"].replace("&", "")
                            if MenuName == "":
                                for CommandItem in self.List_Commands:
                                    if CommandItem[0] == item:
                                        MenuName = CommandItem[2]
                                    if MenuName == "":
                                        continue
                            item = MenuName

                    OrderList: list = self.Dict_RibbonCommandPanel["workbenches"][ WorkBenchName]["toolbars"][Toolbar]["order"]
                    position = OrderList.index(item)
                except Exception:
                    position = 999999

                return position

            ToolbarCommands.sort(key=SortCommands)

            # Go through the list of toolbar commands
            for ToolbarCommand in ToolbarCommands:
                if "separator" in ToolbarCommand:
                    # Create the row in the table
                    # add a row to the table widget
                    self.form.CommandTable_RD.insertRow(
                        self.form.CommandTable_RD.rowCount()
                    )

                    # Define a table widget item
                    Separator = QTableWidgetItem()
                    Separator.setText("Separator")
                    Separator.setData(Qt.ItemDataRole.UserRole, "separator")

                    # Get the last rownumber and set this row with the CommandTable_RDItem
                    RowNumber = self.form.CommandTable_RD.rowCount() - 1
                    # update the data
                    Separator.setData(
                        Qt.ItemDataRole.UserRole,
                        f"{RowNumber}_separator_{WorkBenchName}",
                    )

                    # Add the first cell with the table widget
                    self.form.CommandTable_RD.setItem(RowNumber, 0, Separator)

                    # Create the second cell and set the checkstate according the checkstate as defined earlier
                    Icon_small = QTableWidgetItem()
                    Icon_small.setText("")
                    self.form.CommandTable_RD.setItem(RowNumber, 1, Icon_small)

                    # Create the third cell and set the checkstate according the checkstate as defined earlier
                    Icon_medium = QTableWidgetItem()
                    Icon_medium.setText("")
                    self.form.CommandTable_RD.setItem(RowNumber, 2, Icon_medium)

                    # Create the last cell and set the checkstate according the checkstate as defined earlier
                    Icon_large = QTableWidgetItem()
                    Icon_large.setText("")
                    self.form.CommandTable_RD.setItem(RowNumber, 3, Icon_large)

                    # Define the order based on the order in this table widget
                    Order = []
                    for j in range(self.form.CommandTable_RD.rowCount()):
                        try:
                            Order.append(self.form.CommandTable_RD.item(j, 0).data(Qt.ItemDataRole.UserRole))
                        except Exception:
                            pass

                    # Add or update the dict for the Ribbon command panel
                    StandardFunctions.add_keys_nested_dict(
                        self.Dict_RibbonCommandPanel,
                        ["workbenches", WorkBenchName, "toolbars", Toolbar, "order"],
                    )
                    self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName][
                        "toolbars"
                    ][Toolbar]["order"] = Order

                if (
                    "separator" not in ToolbarCommand
                    and "All" not in ToolbarCommand
                    and ToolbarCommand != ""
                ):
                    # Get the command
                    CommandName = ToolbarCommand

                    # if not, continue
                    if (
                        f"{CommandName}, {WorkBenchName}" not in ShadowList
                        and CommandName is not None
                    ):
                        MenuName = StandardFunctions.CommandInfoCorrections(CommandName)["menuText"]

                        if CommandName.endswith("_ddb"):
                            MenuName = CommandName
                        if MenuName == "":
                            for CommandItem in self.List_Commands:
                                if CommandItem[0] == CommandName:
                                    MenuName = CommandItem[2]
                                if MenuName == "":
                                    continue
                        if len(CommandName.split(", ")) > 1 and CommandName.split(", ")[1].isdigit():
                            # Split the commandname
                            CommandName_1 = CommandName.split(", ")[0]
                            ActionNumber = int(CommandName.split(", ")[1])
                            # Get the parent command
                            ParentCommand = Gui.Command.get(CommandName_1)
                            # If parent is not none, get the action based on the number
                            if ParentCommand is not None:
                                action = ParentCommand.getAction()[ActionNumber]
                                MenuName = action.text()

                        IconName = StandardFunctions.CommandInfoCorrections(CommandName)["pixmap"]
                        if CommandName.endswith("_ddb") and "dropdownButtons" in self.Dict_RibbonCommandPanel:
                            for DropDownCommand, Commands in self.Dict_RibbonCommandPanel["dropdownButtons"].items():
                                for CommandItem in self.List_Commands:
                                    if Commands[0][0] == CommandItem[0]:
                                        IconName = CommandItem[1]
                                        break
                        
                        # get the icon for this command if there isn't one, leave it None
                        Icon = QIcon()
                        Icon = self.ReturnCommandIcon(CommandName)
                        
                        if CommandName.startswith("Std_Macro"):
                            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
                            if CommandName in preferences.GetGroups():
                                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{CommandName}")
                                pixMap = preferences.GetString("Pixmap")
                                Icon = self.ReturnCommandIcon(pixMap)
                                if Icon is None or (Icon is not None and Icon.isNull()):                                                
                                    Icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))
                        
                        # Set the default check states
                        checked_small = Qt.CheckState.Checked
                        checked_medium = Qt.CheckState.Unchecked
                        checked_large = Qt.CheckState.Unchecked
                        Enabled = Qt.CheckState.Checked
                        # set the default size
                        Size = "small"

                        # Go through the toolbars in the Json Ribbon list
                        MenuNameJson = ""
                        for j in range(len(self.List_Workbenches)):
                            if self.List_Workbenches[j][0] == WorkBenchName:
                                try:
                                    if "text" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["commands"][CommandName]:
                                        MenuNameJson = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["commands"][CommandName]["text"]
                                    if "size" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["commands"][CommandName]:
                                        Size = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["commands"][CommandName]["size"]

                                    if Size == "medium":
                                        checked_small = Qt.CheckState.Unchecked
                                        checked_medium = Qt.CheckState.Checked
                                        checked_large = Qt.CheckState.Unchecked
                                        Enabled = Qt.CheckState.Checked
                                    if Size == "large":
                                        checked_small = Qt.CheckState.Unchecked
                                        checked_medium = Qt.CheckState.Unchecked
                                        checked_large = Qt.CheckState.Checked
                                        Enabled = Qt.CheckState.Checked
                                    if Size == "none" or Size == "":
                                        checked_small = Qt.CheckState.Checked
                                        checked_medium = Qt.CheckState.Unchecked
                                        checked_large = Qt.CheckState.Unchecked
                                        Enabled = Qt.CheckState.Unchecked
                                except Exception:
                                    continue

                        MenuNameTabelWidgetItem = ""
                        if MenuNameJson != CommandInfoCorrections(ToolbarCommand)["menuText"].replace("&", "") and ToolbarCommand != "Std_About":
                            MenuNameTabelWidgetItem = MenuNameJson
                        elif MenuName.endswith("_ddb"):
                            MenuNameTabelWidgetItem = MenuName.replace("_ddb", "")
                        else:
                            for CommandItem in self.List_Commands:
                                if CommandItem[0] == CommandName:
                                    MenuNameTabelWidgetItem = (
                                        StandardFunctions.CommandInfoCorrections(
                                            CommandName
                                        )["ActionText"]
                                    )
                        if MenuNameTabelWidgetItem == "":
                            MenuNameTabelWidgetItem = MenuName
                        if MenuNameTabelWidgetItem == "":
                            continue

                        # Create the row in the table
                        # add a row to the table widget
                        self.form.CommandTable_RD.insertRow(self.form.CommandTable_RD.rowCount())

                        # Fill the table widget ----------------------------------------------------------------------------------
                        #
                        # Define a table widget item
                        textAddition = ""
                        CommandWidgetItem = QTableWidgetItem()
                        CommandWidgetItem.setText((MenuNameTabelWidgetItem + textAddition).replace("&", ""))
                        CommandWidgetItem.setData(Qt.ItemDataRole.UserRole, MenuName.replace("&", ""))
                        # If it is a newer version of FreeCAD. use the commandname instead
                        if (
                            StandardFunctions.checkFreeCADVersion(
                                Parameters.FreeCAD_Version["mainVersion"],
                                Parameters.FreeCAD_Version["subVersion"],
                                Parameters.FreeCAD_Version["patchVersion"],
                                Parameters.FreeCAD_Version["gitVersion"],
                            )
                            is True
                        ):
                            CommandWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)

                        CommandWidgetItem.setFlags(CommandWidgetItem.flags() | Qt.ItemFlag.ItemIsEditable)
                        if Icon is not None:
                            CommandWidgetItem.setIcon(Icon)
                        if Icon is None:
                            CommandWidgetItem.setFlags(CommandWidgetItem.flags() & ~Qt.ItemFlag.ItemIsEnabled)
                        # Get the last rownumber and set this row with the CommandTable_RDItem
                        RowNumber = self.form.CommandTable_RD.rowCount() - 1

                        # Add the first cell with the table widget
                        self.form.CommandTable_RD.setItem(RowNumber, 0, CommandWidgetItem)

                        # Create the second cell and set the checkstate according the checkstate as defined earlier
                        Icon_small = QTableWidgetItem()
                        Icon_small.setCheckState(checked_small)
                        self.form.CommandTable_RD.setItem(RowNumber, 1, Icon_small)

                        # Create the third cell and set the checkstate according the checkstate as defined earlier
                        Icon_medium = QTableWidgetItem()
                        Icon_medium.setCheckState(checked_medium)
                        self.form.CommandTable_RD.setItem(RowNumber, 2, Icon_medium)

                        # Create the fourth cell and set the checkstate according the checkstate as defined earlier
                        Icon_large = QTableWidgetItem()
                        Icon_large.setCheckState(checked_large)
                        self.form.CommandTable_RD.setItem(RowNumber, 3, Icon_large)

                        # Create the last cell and set the checkstaat according the checkstate as defined earlier
                        Enabled_item = QTableWidgetItem()
                        Enabled_item.setCheckState(Enabled)
                        self.form.CommandTable_RD.setItem(RowNumber, 4, Enabled_item)

                        # Double check the workbench name
                        WorkBenchName = self.form.WorkbenchList_RD.currentData(Qt.ItemDataRole.UserRole)[0]

                        # Define the order based on the order in this table widget
                        Order = []
                        for j in range(self.form.CommandTable_RD.rowCount()):
                            if self.form.CommandTable_RD.item(j, 0).data(Qt.ItemDataRole.UserRole) != "":
                                Order.append(self.form.CommandTable_RD.item(j, 0).data(Qt.ItemDataRole.UserRole))

                        # Add or update the dict for the Ribbon command panel
                        StandardFunctions.add_keys_nested_dict(
                            self.Dict_RibbonCommandPanel,
                            [
                                "workbenches",
                                WorkBenchName,
                                "toolbars",
                                Toolbar,
                                "order",
                            ],
                        )
                        StandardFunctions.add_keys_nested_dict(
                            self.Dict_RibbonCommandPanel,
                            [
                                "workbenches",
                                WorkBenchName,
                                "toolbars",
                                Toolbar,
                                "commands",
                                CommandName,
                            ],
                        )
                        self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"
                        ][Toolbar]["order"] = Order
                        self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["commands"][CommandName] = {
                            "size": Size,
                            "text": MenuName,
                            "icon": IconName,
                        }

                        # Set the IconOnly_Toolbars control
                        if Toolbar in self.List_IconOnly_Toolbars:
                            self.form.IconOnly_RD.setCheckState(Qt.CheckState.Checked)
                        else:
                            self.form.IconOnly_RD.setCheckState(Qt.CheckState.Unchecked)

                        # Add the command to the shadow list
                        ShadowList.append(f"{CommandName}, {WorkBenchName}")
        return

    def on_AddSeparator_RD_clicked(self):
        # Get the correct workbench name
        WorkBenchName = self.form.WorkbenchList_RD.currentData(
            Qt.ItemDataRole.UserRole
        )[0]

        # Get the toolbar name
        Toolbar = self.form.PanelOrder_RD.selectedItems()[0].data(Qt.ItemDataRole.UserRole)

        # Define a table widget item
        CommandTable_RDItem = QTableWidgetItem()
        CommandTable_RDItem.setText("Separator")
        CommandTable_RDItem.setData(Qt.ItemDataRole.UserRole, "separator")

        # Get the last rownumber and set this row with the CommandTable_RDItem
        RowNumber = self.form.CommandTable_RD.rowCount()
        if len(self.form.CommandTable_RD.selectedItems()) > 0:
            RowNumber = self.form.CommandTable_RD.currentRow()
        # update the data
        CommandTable_RDItem.setData(
            Qt.ItemDataRole.UserRole, f"{RowNumber}_separator_{WorkBenchName}"
        )
        self.form.CommandTable_RD.insertRow(RowNumber)

        # Add the first cell with the table widget
        self.form.CommandTable_RD.setItem(RowNumber, 0, CommandTable_RDItem)

        # Create the second cell and set the checkstate according the checkstate as defined earlier
        Icon_small = QTableWidgetItem()
        Icon_small.setText("")
        self.form.CommandTable_RD.setItem(RowNumber, 1, Icon_small)

        # Create the third cell and set the checkstate according the checkstate as defined earlier
        Icon_medium = QTableWidgetItem()
        Icon_medium.setText("")
        self.form.CommandTable_RD.setItem(RowNumber, 2, Icon_medium)

        # Create the last cell and set the checkstate according the checkstate as defined earlier
        Icon_large = QTableWidgetItem()
        Icon_large.setText("")
        self.form.CommandTable_RD.setItem(RowNumber, 3, Icon_large)

        self.form.CommandTable_RD.selectRow(RowNumber)

        # Double check the workbench name
        WorkBenchName = self.form.WorkbenchList_RD.currentData(
            Qt.ItemDataRole.UserRole
        )[0]

        # Define the order based on the order in this table widget
        Order = []
        for i in range(self.form.CommandTable_RD.rowCount()):
            try:
                Order.append(self.form.CommandTable_RD.item(i, 0).data(Qt.ItemDataRole.UserRole))
            except Exception:
                pass

        # Add or update the dict for the Ribbon command panel
        StandardFunctions.add_keys_nested_dict(
            self.Dict_RibbonCommandPanel,
            ["workbenches", WorkBenchName, "toolbars", Toolbar, "order"],
        )
        self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar][
            "order"
        ] = Order

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)
        return

    def on_RemoveSeparator_RD_clicked(self):
        self.Remove_TableItem(self.form.CommandTable_RD, "separator")

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_IconOnly_RD_clicked(self):
        if self.form.IconOnly_RD.isChecked() is True:
            toolbar = self.form.PanelList_RD.currentData(Qt.ItemDataRole.UserRole)
            if toolbar not in self.List_IconOnly_Toolbars:
                self.List_IconOnly_Toolbars.append(toolbar)

        if self.form.IconOnly_RD.isChecked() is False:
            toolbar = self.form.PanelList_RD.currentData(Qt.ItemDataRole.UserRole)
            if toolbar in self.List_IconOnly_Toolbars:
                self.List_IconOnly_Toolbars.remove(toolbar)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_TableCell_RD_changed(self, Item: QTableWidgetItem):
        if Item.isSelected():
            text = Item.text()
            if text == "":
                MenuNameTranslated = CommandInfoCorrections(
                    Item.data(Qt.ItemDataRole.UserRole)
                )["ActionText"]
                Item.setText(MenuNameTranslated)

            # Update the data with the (text)changed
            self.UpdateData()
            # Update the order of the commands
            self.on_PanelOrder_RD_changed()

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)

        return

    def on_TableCell_RD_clicked(self, Item: QTableWidgetItem):
        # Get the row and column of the clicked item (cell)
        row = Item.row()
        column = Item.column()
        if column == 0:
            return

        # Go through the cells in the first row. If checkstate is checked, uncheck the other cells in all other rows
        try:
            CheckState = self.form.CommandTable_RD.item(row, column).checkState()
            if row == 0:
                for i1 in range(1, self.form.CommandTable_RD.columnCount() - 1):
                    if CheckState == Qt.CheckState.Checked:
                        if i1 == column:
                            self.form.CommandTable_RD.item(0, i1).setCheckState(
                                Qt.CheckState.Checked
                            )
                            self.form.CommandTable_RD.item(0, 4).setCheckState(
                                Qt.CheckState.Checked
                            )
                        else:
                            self.form.CommandTable_RD.item(0, i1).setCheckState(
                                Qt.CheckState.Unchecked
                            )
                    for i2 in range(1, self.form.CommandTable_RD.rowCount()):
                        if (
                            self.form.CommandTable_RD.item(i2, 0).text().lower()
                            != "separator"
                        ):
                            if i1 == column:
                                self.form.CommandTable_RD.item(i2, i1).setCheckState(
                                    CheckState
                                )
                                self.form.CommandTable_RD.item(i2, 4).setCheckState(
                                    Qt.CheckState.Checked
                                )
                            if i1 != column:
                                self.form.CommandTable_RD.item(i2, i1).setCheckState(
                                    Qt.CheckState.Unchecked
                                )
                if (
                    column == 4
                    and self.form.CommandTable_RD.item(0, column).checkState()
                    == Qt.CheckState.Unchecked
                ):
                    for i1 in range(1, self.form.CommandTable_RD.columnCount()):
                        for i2 in range(1, self.form.CommandTable_RD.rowCount()):
                            self.form.CommandTable_RD.item(i2, i1).setCheckState(
                                Qt.CheckState.Unchecked
                            )

            # Get the checkedstate from the clicked cell
            CheckState = self.form.CommandTable_RD.item(row, column).checkState()
            # Go through the cells in the row. If checkstate is checked, uncheck the other cells in the row
            IsChecked = False
            for i3 in range(1, self.form.CommandTable_RD.columnCount() - 1):
                if CheckState == Qt.CheckState.Checked:
                    TableCell = self.form.CommandTable_RD.item(row, i3)
                    if TableCell is not None:
                        if i3 == column:
                            TableCell.setCheckState(Qt.CheckState.Checked)
                            self.form.CommandTable_RD.item(row, 4).setCheckState(
                                Qt.CheckState.Checked
                            )
                            IsChecked = True
                        else:
                            TableCell.setCheckState(Qt.CheckState.Unchecked)
            # If the selected cell is in the last column and is unchecked,
            # the command will be disabled and all cells needs to be unchecked
            if (
                column == 4
                and self.form.CommandTable_RD.item(row, column).checkState()
                == Qt.CheckState.Unchecked
            ):
                for i4 in range(1, self.form.CommandTable_RD.columnCount() - 1):
                    self.form.CommandTable_RD.item(row, i4).setCheckState(
                        Qt.CheckState.Unchecked
                    )
            # If nothing is checked, the command is disabled. Set the last cell accordingly
            if IsChecked is False:
                self.form.CommandTable_RD.item(row, 4).setCheckState(
                    Qt.CheckState.Unchecked
                )

            # Update the data
            self.UpdateData()
            # Update the order of the commands
            self.on_PanelOrder_RD_changed()

            # Enable the apply button
            if self.CheckChanges() is True:
                self.form.UpdateJson.setEnabled(True)
        except Exception as e:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
            pass

        return

    def on_MoveUpCommandTable_RD_clicked(self):
        self.MoveItem_CommandTable(self.form.CommandTable_RD, True)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveDownCommandTable_RD_clicked(self):
        self.MoveItem_CommandTable(self.form.CommandTable_RD, False)

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveUpPanel_RD_clicked(self):
        self.MoveItem(self.form.PanelOrder_RD, True)
        self.on_PanelOrder_RD_changed()

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveDownPanel_RD_clicked(self):
        self.MoveItem(self.form.PanelOrder_RD, False)
        self.on_PanelOrder_RD_changed()

        # Enable the apply button
        if self.CheckChanges() is True:
            self.form.UpdateJson.setEnabled(True)

        return

    def on_PanelOrder_RD_changed(self):
        # Get the correct workbench name
        WorkBenchName = self.form.WorkbenchList_RD.currentData(
            Qt.ItemDataRole.UserRole
        )[0]

        ToolbarOrder = []
        for i2 in range(self.form.PanelOrder_RD.count()):
            Toolbar = self.form.PanelOrder_RD.item(i2).data(Qt.ItemDataRole.UserRole)
            ToolbarOrder.append(Toolbar)

        if len(ToolbarOrder) > 0:
            StandardFunctions.add_keys_nested_dict(
                self.Dict_RibbonCommandPanel,
                [
                    "workbenches",
                    WorkBenchName,
                    "toolbars",
                    "order",
                ],
            )
            self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][
                "order"
            ] = ToolbarOrder
        return

    # endregion

    # region - Form buttons tab
    def on_RestoreJson_clicked(self):
        with QScopedCursorOverride():
            self.form.setWindowFlags(Qt.WindowType.WindowStaysOnBottomHint)
            # get the path for the Json file
            JsonPath = ConfigDirectory
            JsonFile = os.path.join(JsonPath, "RibbonStructure.json")

            BackupFiles: list = []
            # returns a list of names (with extension, without full path) of all files
            # in backup path
            for name in os.listdir(pathBackup):
                if os.path.isfile(os.path.join(pathBackup, name)):
                    if name.lower().endswith("json"):
                        BackupFiles.append(name)
            # Sort the backup files in reversed order
            BackupFiles.sort(reverse=True)

            if len(BackupFiles) > 0:
                SelectedFile = StandardFunctions.Mbox(
                    translate("FreeCAD Ribbon", "Select a backup file"),
                    "",
                    21,
                    "NoIcon",
                    BackupFiles[0],
                    BackupFiles,
                )
                BackupFile = os.path.join(pathBackup, SelectedFile)
                result = shutil.copy(BackupFile, JsonFile)
                StandardFunctions.Print(
                    translate(
                        "FreeCAD Ribbon", "Ribbon bar set back to settings from: {}"
                    ).format(result),
                    "Warning",
                )

                message = translate(
                    "FreeCAD Ribbon",
                    "Settings reset to {}!\nYou must restart FreeCAD for changes to take effect.",
                ).format(SelectedFile)
                answer = StandardFunctions.RestartDialog(message=message)
                if answer == "yes":
                    StandardFunctions.restart_freecad()

            self.form.close()
        return

    def on_ResetJson_clicked(self):
        with QScopedCursorOverride():
            self.form.setWindowFlags(Qt.WindowType.WindowStaysOnBottomHint)
            # get the path for the Json file
            JsonPath = ConfigDirectory
            JsonFile = os.path.join(JsonPath, "RibbonStructure.json")

            BackupFile = os.path.join(JsonPath, "RibbonStructure_default.json")

            # Add a warning message with an option to back out
            message = translate(
                "FreeCAD Ribbon",
                "Do you really want to reset the ribbon? All customizations will be gone!",
            )
            answer = StandardFunctions.Mbox(message, "FreeCAD Ribbon", 1, "Warning")
            if answer == "yes":
                message = translate(
                    "FreeCAD Ribbon",
                    "Settings reset to default!\nYou must restart FreeCAD for changes to take effect.",
                )

                result = shutil.copy(BackupFile, JsonFile)
                StandardFunctions.Print(
                    translate("FreeCAD Ribbon", "Ribbon bar reset from {}!").format(result),
                    "Warning",
                )
                answer = StandardFunctions.RestartDialog(message=message)
                if answer == "yes":
                    StandardFunctions.restart_freecad()

                DockWidget = mw.findChild(QDockWidget, "RibbonLayout")
                if DockWidget is not None:
                    DockWidget.deleteLater()
                
                self.form.close()
        return

    @staticmethod
    def on_UpdateJson_clicked(self):
        self.WriteJson()
        # Set the button disabled
        self.form.UpdateJson.setDisabled(True)
        return

    # @staticmethod
    def on_Close_clicked(self):
        # with QScopedCursorOverride():
        self.WriteJson()

        # Set the size of the window to the previous state
        Parameters_Ribbon.Settings.SetIntSetting("LayoutDialog_Height", self.form.height())
        Parameters_Ribbon.Settings.SetIntSetting("LayoutDialog_Width", self.form.width())
        
        DockWidget = mw.findChild(QDockWidget, "RibbonLayout")
        if DockWidget is not None:
            DockWidget.deleteLater()

        # Close the form
        self.form.close()

        # show the restart dialog
        if self.CheckChanges():
            result = StandardFunctions.RestartDialog(includeIcons=True)
        return
    
    # @staticmethod
    def on_SaveCurrentLayout_clicked(self):
        # with QScopedCursorOverride():
        self.WriteJson()
        
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        LayoutName = RibbonBar.AddUserLayout(LayoutName="",Dict=self.Dict_RibbonCommandPanel)    

        # Set the size of the window to the previous state
        Parameters_Ribbon.Settings.SetIntSetting(
            "LayoutDialog_Height", self.form.height()
        )
        Parameters_Ribbon.Settings.SetIntSetting(
            "LayoutDialog_Width", self.form.width()
        )
        
        DockWidget = mw.findChild(QDockWidget, "RibbonLayout")
        if DockWidget is not None:
            DockWidget.deleteLater()
        # Emit a close signal
        # self.closeSignal.emit()
        # Close the form
        self.form.close()

        # show the restart dialog
        RibbonBar.handleLayoutMenuAction(LayoutName)
        return

    @staticmethod
    def on_Cancel_clicked(self):
        # Set the size of the window to the previous state
        Parameters_Ribbon.Settings.SetIntSetting(
            "LayoutDialog_Height", self.form.height()
        )
        Parameters_Ribbon.Settings.SetIntSetting(
            "LayoutDialog_Width", self.form.width()
        )
        DockWidget = mw.findChild(QDockWidget, "RibbonLayout")
        if DockWidget is not None:
            DockWidget.deleteLater()
        # Emit a close signal
        # self.closeSignal.emit()
        # Close the form
        self.form.close()
        return

    @staticmethod
    def on_Helpbutton_clicked(self):
        if self.ReproAdress != "" or self.ReproAdress is not None:
            if not self.ReproAdress.endswith("/"):
                self.ReproAdress = self.ReproAdress + "/"

            Adress = self.ReproAdress + "wiki"
            webbrowser.open(Adress, new=2, autoraise=True)
        return

    # endregion

    # endregion---------------------------------------------------------------------------------------

    # region - Functions------------------------------------------------------------------------------
    def addWorkbenches(self):
        ShadowList = []  # List to add the commands and prevent duplicates

        # Fill the Workbenches available, selected and workbench list
        self.form.WorkbenchList_IS.clear()
        self.form.ImportWorkbenchSelector_IS.clear()
        self.form.WorkbenchList_RD.clear()
        self.form.WorkbenchesAvailable_IW.clear()
        self.form.WorkbenchesSelected_IW.clear()
        self.form.WorkbenchList_CP.clear()
        self.form.ListCategory_QC.clear()
        self.form.ListCategory_EP.clear()
        self.form.ListCategory_NP.clear()
        self.form.ListCategory_DDB.clear()

        # Add "All" to the categoryListWidgets
        All_KeyWord = translate("FreeCAD Ribbon", "All")
        self.form.ListCategory_QC.addItem(All_KeyWord, "All", [All_KeyWord, "All", "All"])
        self.form.ListCategory_EP.addItem(All_KeyWord, "All", [All_KeyWord, "All", "All"])
        self.form.ListCategory_NP.addItem(All_KeyWord, "All", [All_KeyWord, "All", "All"])
        self.form.ListCategory_DDB.addItem(All_KeyWord, "All", [All_KeyWord, "All", "All"])

        # Add "Global" to the list for the panels
        Global_KeyWord = translate("FreeCAD Ribbon", "Global")
        self.form.WorkbenchList_NP.addItem(Gui.getIcon("freecad"), Global_KeyWord)

        # Add "Standard" to the list for the panels
        Standard_KeyWord = translate("FreeCAD Ribbon", "Standard")
        self.form.ListCategory_QC.addItem(Gui.getIcon("freecad"), Standard_KeyWord, [Standard_KeyWord, "Standard", "Standard"])
        # self.form.ListCategory_EP.addItem(Gui.getIcon("freecad"), Standard_KeyWord)
        self.form.WorkbenchList_NP.addItem(Gui.getIcon("freecad"), Standard_KeyWord, [Standard_KeyWord, "Standard", "Standard"])
        self.form.ListCategory_DDB.addItem(Gui.getIcon("freecad"), Standard_KeyWord, [Standard_KeyWord, "Standard", "Standard"])
        
        # Add "Macro" to the list for the panels
        Standard_KeyWord = translate("FreeCAD Ribbon", "Macro buttons")
        self.form.ListCategory_QC.addItem(Gui.getIcon("media-record"), Standard_KeyWord, [Standard_KeyWord, "Macro", "Macro"])
        self.form.ListCategory_NP.addItem(Gui.getIcon("media-record"), Standard_KeyWord, [Standard_KeyWord, "Macro", "Macro"])
        self.form.ListCategory_DDB.addItem(Gui.getIcon("media-record"), Standard_KeyWord, [Standard_KeyWord, "Macro", "Macro"])

        ListWidgetItem_IS = QListWidgetItem()
        ListWidgetItem_IS.setText("All")
        ListWidgetItem_IS.setData(Qt.ItemDataRole.UserRole, ["All", "", "All", {}])
        self.form.WorkbenchList_IS.addItem(ListWidgetItem_IS)

        # Sort the workbenches according the order of tabs
        def sortWorkbenches(item):
            WorkbenchOrderedList: list = Parameters.TAB_ORDER.split(",")
            
            position = None
            try:
                position = WorkbenchOrderedList.index(item[0])
            except ValueError as e:
                position = 999999
            return position
            
        self.List_Workbenches.sort(key=sortWorkbenches)   

        WorkbenchName =""
        for workbench in self.List_Workbenches:
            WorkbenchName = workbench[0]
            WorkbenchTitle = workbench[2]                        

            if [WorkbenchName, WorkbenchTitle] not in ShadowList:
                # Default a workbench is selected
                # if in List_IgnoredWorkbenches, set IsSelected to false
                IsSelected = True
                for IgnoredWorkbench in self.List_IgnoredWorkbenches:
                    if WorkbenchTitle == IgnoredWorkbench or IgnoredWorkbench == WorkbenchName:
                        IsSelected = False

                # Define a new ListWidgetItem.
                ListWidgetItem_IW = QListWidgetItem()
                ListWidgetItem_IW.setText(WorkbenchTitle)
                ListWidgetItem_IW.setData(Qt.ItemDataRole.UserRole, workbench)
                Icon = QIcon()
                for item in self.List_WorkBenchIcons:
                    if item[0] == WorkbenchName:
                        Icon = item[1]
                if Icon is None:
                    Icon = Gui.getIcon(workbench[1])

                if Icon is not None:
                    ListWidgetItem_IW.setIcon(Icon)

                # Add the ListWidgetItem to the correct ListWidget
                if IsSelected is False:
                    self.form.WorkbenchesAvailable_IW.addItem(ListWidgetItem_IW)
                if IsSelected is True:                    
                    # Add the listwidgetItem to all workbench listwidgets
                    self.form.WorkbenchesSelected_IW.addItem(ListWidgetItem_IW)
                    self.form.WorkbenchList_IS.addItem(ListWidgetItem_IW.clone())
                    self.form.WorkbenchList_RD.addItem(
                        Icon,
                        WorkbenchTitle,
                        workbench,
                    )
                    # Add the ListWidgetItem also to the second WorkbenchList_RD.
                    self.form.WorkbenchList_CP.addItem(
                        Icon,
                        WorkbenchTitle,
                        workbench,
                    )

                    # Add the ListWidgetItem also to the second WorkbenchList_RD.
                    self.form.WorkbenchList_NP.addItem(
                        Icon,
                        WorkbenchTitle,
                        workbench,
                    )

                    # Add the ListWidgetItem also to the categoryListWidgets
                    self.form.ImportWorkbenchSelector_IS.addItem(
                        Icon,
                        WorkbenchTitle,
                        workbench,
                    )
                    self.form.ListCategory_QC.addItem(
                        Icon,
                        WorkbenchTitle,
                        workbench,
                    )
                    self.form.ListCategory_EP.addItem(
                        Icon,
                        WorkbenchTitle,
                        workbench,
                    )
                    self.form.ListCategory_NP.addItem(
                        Icon,
                        WorkbenchTitle,
                        workbench,
                    )
                    self.form.ListCategory_DDB.addItem(
                        Icon,
                        WorkbenchTitle,
                        workbench,
                    )

            ShadowList.append([WorkbenchName, WorkbenchTitle])

        self.form.ListCategory_QC.setCurrentText(All_KeyWord)
        self.form.ListCategory_EP.setCurrentText(All_KeyWord)
        self.form.ListCategory_NP.setCurrentText(All_KeyWord)
        self.form.ListCategory_DDB.setCurrentText(All_KeyWord)

        # Set the text in the combobox to the name of the active workbench
        self.form.WorkbenchList_RD.setCurrentText(
            StandardFunctions.TranslationsMapping(
                WorkbenchName, Gui.activeWorkbench().name()
            )
        )
        self.form.WorkbenchList_CP.setCurrentText(
            StandardFunctions.TranslationsMapping(
                WorkbenchName, Gui.activeWorkbench().name()
            )
        )

        return

    def ExcludedToolbars(self):
        self.form.PanelsToExclude_EP.clear()
        self.form.PanelsExcluded_EP.clear()

        for Toolbar in self.StringList_Toolbars:
            IsSelected = False
            for IgnoredToolbar in self.List_IgnoredToolbars:
                if Toolbar[0] == IgnoredToolbar:
                    IsSelected = True

            if type(Toolbar[0]) is str and Toolbar[0] != "":
                # Get the translated toolbar name
                if len(Toolbar) == 4:
                    ToolbarTransLated = Toolbar[3]
                else:
                    ToolbarTransLated = Toolbar[0]
                    
                # Check if an alternative name is present in the dict
                WorkBenchItem = Toolbar[2]
                if type(WorkBenchItem) is str:
                    if ("workbenches" in self.Dict_RibbonCommandPanel 
                    and WorkBenchItem in self.Dict_RibbonCommandPanel["workbenches"] 
                    and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]
                    ):
                        for Toolbar_2 in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"]:
                            if Toolbar_2 == Toolbar[0]:
                                if "title" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][Toolbar_2]:
                                    ToolbarTransLated = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][Toolbar_2]["title"]

                    ListWidgetItem = QListWidgetItem()
                    ListWidgetItem.setText(ToolbarTransLated.replace("&", ""))
                    ListWidgetItem.setData(Qt.ItemDataRole.UserRole, Toolbar[0])
                    if IsSelected is False:
                        IsInlist = False
                        for i in range(self.form.PanelsToExclude_EP.count()):
                            ToolbarItem = self.form.PanelsToExclude_EP.item(i)
                            if ToolbarItem.data(Qt.ItemDataRole.UserRole) == Toolbar[0]:
                                IsInlist = True

                        if IsInlist is False:
                            self.form.PanelsToExclude_EP.addItem(ListWidgetItem)
                    if IsSelected is True:
                        IsInlist = False
                        for i in range(self.form.PanelsExcluded_EP.count()):
                            ToolbarItem = self.form.PanelsExcluded_EP.item(i)
                            if ToolbarItem.data(Qt.ItemDataRole.UserRole) == Toolbar[0]:
                                IsInlist = True

                        if IsInlist is False:
                            self.form.PanelsExcluded_EP.addItem(ListWidgetItem)
        return

    def LoadCommands(self):
        """Fill the Quick Commands Available and Selected"""
        self.form.CommandsAvailable_QC.clear()
        self.form.CommandsSelected_QC.clear()
        self.form.CommandsAvailable_DDB.clear()
        self.form.CommandsAvailable_NP.clear()
        self.form.CommandList_DDB.clear()
        
        # Set the stylesheet for the listwidgets
        stylesheet = """ QToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }"""
        self.form.CommandsAvailable_NP.setStyleSheet(stylesheet)
        self.form.CommandList_DDB.setStyleSheet(stylesheet)
        self.form.CommandsAvailable_DDB.setStyleSheet(stylesheet)
        self.form.NewControl_DDB.setStyleSheet(stylesheet)
        self.form.CommandsAvailable_NP.setStyleSheet(stylesheet)
        self.form.CommandList_DDB.setStyleSheet(stylesheet)

        ShadowList = []  # List to add the commands and prevent duplicates        
        # Add the commands
        for CommandItem in self.List_Commands:
            isDDB = False
            CommandName = CommandItem[0]
            
            if CommandName is None or CommandName == "":
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print("Ribbon UI: command skipped", 'Warning')
                continue
            MenuNameTranslated = CommandItem[2].replace("&", "")  # Not translated
            if len(CommandItem) == 5:
                MenuNameTranslated = CommandItem[4].replace("&", "")  # Translated
            # Remove numbers from dropdown child commands
            if MenuNameTranslated.split(" ")[0].isdigit() is True:
                MenuNameTranslated = MenuNameTranslated.split(" ")[1]
            # Remove any suffix frp, the menuname
            if CommandName.endswith("_ddb"):
                MenuNameTranslated = CommandName.replace("_ddb", "")
                isDDB = True
                
            # If the command is from an ignored workbench, skip it
            WorkBenchName = CommandItem[3]            
            WorkbenchTitle = ""
            
            Icon = QIcon()
            Icon = self.ReturnCommandIcon(CommandName)
                            
            # Check if there are custom names and use that
            if ("workbenches" in self.Dict_RibbonCommandPanel 
                and WorkBenchName in self.Dict_RibbonCommandPanel["workbenches"] 
                and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]
            ):
                for ToolBar in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]:
                    if("commands" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]
                        and len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"]) > 0
                    ):
                        for CommandName_2 in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"]:
                            if (CommandName == CommandName_2 
                                and "text" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]
                                and self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"] != ""
                                and self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"] != MenuNameTranslated
                            ):
                                MenuNameTranslated = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"]
            
            # Get the data from the parameters if it is a macro button or a dropdown with the first command a macro button
            pixMap = ""
            FirstCommand = CommandName
            # If the command is a dropdown button, use its first command as an icon
            if isDDB:
                FirstCommand = self.Dict_RibbonCommandPanel["dropdownButtons"][CommandName][0][0]            
            if FirstCommand.startswith("Std_Macro") or (FirstCommand != "" and isDDB):
                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
                if FirstCommand in preferences.GetGroups():
                    preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{FirstCommand}")
                    
                    # Get the command info
                    if CommandName.startswith("Std_Macro"):
                        MenuNameTranslated = preferences.GetString("Menu")
                    pixMap = preferences.GetString("Pixmap")
                    
                    # Set the icon
                    Icon = self.ReturnCommandIcon(pixMap)
                    if Icon is None or (Icon is not None and Icon.isNull()):                                                
                        Icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))
            
            try:
                WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText
            except Exception:
                pass
            if WorkBenchName in self.List_IgnoredWorkbenches or WorkbenchTitle in self.List_IgnoredWorkbenches:
                continue

            if MenuNameTranslated != "":
                if CommandName not in ShadowList:
                    Text = MenuNameTranslated
                    ListWidgetItem = QListWidgetItem()
                    ListWidgetItem.setText(Text)
                    ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
                    
                    if Icon is not None and Icon.isNull() is False:
                        # Check if there is an Icon. if not add a replacement
                        if Icon.pixmap(64,64).toImage().bytesPerLine() < 256:
                            # Icon = Gui.getIcon("preferences-workbenches")
                            # ListWidgetItem.setIcon(Icon)
                            continue
                        
                        ListWidgetItem.setIcon(Icon)
                        ListWidgetItem.setToolTip(CommandName)  # Use the tooltip to store the actual command.

                        # Add the ListWidgetItem to the correct ListWidget
                        #
                        # Default a command is not selected
                        IsSelected = False
                        for QuickCommand in self.List_QuickAccessCommands:
                            if CommandItem[0] == QuickCommand:
                                IsSelected = True

                        if Icon is not None and Icon.isNull() is False:
                            if IsSelected is False:
                                IsInlist = False
                                for i in range(self.form.CommandsAvailable_QC.count()):
                                    Command = self.form.CommandsAvailable_QC.item(i)
                                    if (
                                        Command.data(Qt.ItemDataRole.UserRole)
                                        == CommandName
                                    ):
                                        IsInlist = True

                                if IsInlist is False:
                                    self.form.CommandsAvailable_QC.addItem(ListWidgetItem)
                            if IsSelected is True:
                                IsInlist = False
                                for i in range(self.form.CommandsSelected_QC.count()):
                                    Command = self.form.CommandsSelected_QC.item(i)
                                    if (
                                        Command.data(Qt.ItemDataRole.UserRole)
                                        == CommandName
                                    ):
                                        IsInlist = True

                                if IsInlist is False:
                                    self.form.CommandsSelected_QC.addItem(ListWidgetItem)

                            # Add clones of the listWidgetItem to the other listwidgets
                            self.form.CommandsAvailable_NP.addItem(ListWidgetItem.clone())
                            # Append a clone of the item to the listwidget item list
                            self.listWidgetItems.append(ListWidgetItem.clone())
                            self.listWidgetItems_QC.append(ListWidgetItem.clone())
                            self.listWidgetItems_NP.append(ListWidgetItem.clone())
                            
                            command = Gui.Command.get(CommandName)
                            if command is not None and len(command.getAction()) == 1 or CommandName.startswith("Std_Macro"):
                                # Add clones of the listWidgetItem to the other listwidgets
                                self.form.CommandsAvailable_DDB.addItem(ListWidgetItem.clone())
                                # Append a clone of the item to the listwidget item list
                                self.listWidgetItems_DDB.append(ListWidgetItem.clone())
                            
                    # If there are any dropdown buttons in the json file, add them to the dropdown list
                    if (str(CommandName).endswith("_ddb") and "dropdownButtons" in self.Dict_RibbonCommandPanel):
                        self.form.CommandList_DDB.addItem(CommandName.replace("_ddb", "")) 
                    
                    ShadowList.append(CommandName)

        # Add separators to the CommandsSelected_QC listwidget
        for i in range(len(self.List_QuickAccessCommands)):
            if "separator" in self.List_QuickAccessCommands[i]:
                ListWidgetItem = QListWidgetItem()
                ListWidgetItem.setText("Separator")
                ListWidgetItem.setData(Qt.ItemDataRole.UserRole, "separator")                
                self.form.CommandsSelected_QC.insertItem(i, ListWidgetItem)
        
        # Add a "new" item to the dropdown list
        self.form.CommandList_DDB.addItem(translate("FreeCAD Ribbon", "New"), "new")
        self.form.CommandList_DDB.setCurrentText(translate("FreeCAD Ribbon", "New"))
        return

    def LoadPanels(self):
        self.form.Panels_IS.clear()
        self.form.CustomToolbarSelector_CP.clear()
        self.form.CustomToolbarSelector_NP.clear()

        # -- Initial setup tab --
        ShadowList = []  # List to add the commands and prevent duplicates
        for ToolBarItem in self.StringList_Toolbars:
            if ToolBarItem[0] not in ShadowList and ToolBarItem[0] != "":
                # Get the translated toolbar name
                if len(ToolBarItem) == 4:
                    ToolbarTransLated = ToolBarItem[3]
                else:
                    ToolbarTransLated = ToolBarItem[0]
                
                # Check if an alternative name is present in the dict
                WorkBenchItem = ToolBarItem[2]
                if ("workbenches" in self.Dict_RibbonCommandPanel 
                and WorkBenchItem in self.Dict_RibbonCommandPanel["workbenches"] 
                and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]
                ):
                    for ToolBar in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"]:
                        if ToolBar == ToolBarItem[0]:
                            if "title" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]:
                                ToolbarTransLated = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["title"]

                ListWidgetItem = QListWidgetItem()
                ListWidgetItem.setText(ToolbarTransLated.replace("&", ""))
                ListWidgetItem.setData(Qt.ItemDataRole.UserRole, ToolBarItem)

                self.form.Panels_IS.addItem(ListWidgetItem)

                ShadowList.append(ToolBarItem[0])

        # -- Custom panel tab --
        self.form.CustomToolbarSelector_CP.addItem(translate("FreeCAD Ribbon", "New"), "new")
        try:
            for WorkBenchName in self.Dict_CustomToolbars["customToolbars"]:
                WorkBenchTitle = ""
                for WorkBenchItem in self.List_Workbenches:
                    if WorkBenchItem[0] == WorkBenchName:
                        WorkBenchTitle = WorkBenchItem[2]
                for CustomPanelTitle in self.Dict_CustomToolbars["customToolbars"][
                    WorkBenchName
                ]:
                    if WorkBenchTitle != "":
                        self.form.CustomToolbarSelector_CP.addItem(
                            f'{CustomPanelTitle.replace("_custom", "")}, {WorkBenchTitle}'
                        )
                        self.form.PanelsToExclude_EP.addItem(
                            f'{CustomPanelTitle.replace("_custom", "")}, {WorkBenchTitle}'
                        )
        except Exception as e:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
            pass

        # -- Load the newPanels --
        try:
            for WorkBenchName in self.Dict_NewPanels["newPanels"]:
                WorkBenchTitle = ""
                for WorkBenchItem in self.List_Workbenches:
                    if WorkBenchItem[0] == WorkBenchName:
                        WorkBenchTitle = WorkBenchItem[2]
                if WorkBenchName == "Global":
                    WorkBenchTitle = WorkBenchName

                for NewPanelItem in self.Dict_NewPanels["newPanels"][WorkBenchName]:
                    NewPanelTitle = str(NewPanelItem).removesuffix("_newPanel")
                    # If the custom panel is not in the json file, add it to the QComboBox
                    self.form.CustomToolbarSelector_NP.addItem(f"{NewPanelTitle}, {WorkBenchTitle}")
                    # Set the Custom panel as current text for the QComboBox
                    self.form.CustomToolbarSelector_NP.setCurrentText(f"{NewPanelTitle}")
                    self.form.PanelsToExclude_EP.addItem(f"{NewPanelTitle}")
                    self.form.Panels_IS.addItem(f"{NewPanelTitle}")
            self.on_CustomToolbarSelector_NP_activated()
        except Exception as e:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
            pass
        # Add a "new" item to the dropdown list and set it current
        self.form.CustomToolbarSelector_NP.addItem(
            translate("FreeCAD Ribbon", "New"), "new"
        )
        self.form.CustomToolbarSelector_NP.setCurrentText(
            translate("FreeCAD Ribbon", "New")
        )
        # clear the text of the panel name
        self.form.PanelName_NP.clear()
        self.form.NewPanel_NP.clear()
        return

    def UpdateData(self):
        for i1 in range(1, self.form.CommandTable_RD.rowCount()):
            row = i1

            WorkBenchName = self.form.WorkbenchList_RD.currentData(Qt.ItemDataRole.UserRole)[0]
            try:
                # get the name of the toolbar
                # Toolbar = self.form.PanelList_RD.currentData(Qt.ItemDataRole.UserRole)
                Toolbar = self.form.PanelOrder_RD.currentItem().data(Qt.ItemDataRole.UserRole)
                  # create a empty size string
                Size = ""
                # Define empty strings for the command name and icon name
                CommandName = ""
                IconName = ""
                # Get the menu name from the text value. This can be changed.
                MenuName = self.form.CommandTable_RD.item(row, 0).data(Qt.ItemDataRole.UserRole)
                # Get the menuname from the command list
                for i2 in range(len(self.List_Commands)):
                    if MenuName == self.List_Commands[i2][2]:
                        CommandName = self.List_Commands[i2][0]
                
                # If it is a newer version of FreeCAD. use the commandname instead
                if (
                    StandardFunctions.checkFreeCADVersion(
                        Parameters.FreeCAD_Version["mainVersion"],
                        Parameters.FreeCAD_Version["subVersion"],
                        Parameters.FreeCAD_Version["patchVersion"],
                        Parameters.FreeCAD_Version["gitVersion"],
                    )
                    is True
                ):
                    CommandName = self.form.CommandTable_RD.item(row, 0).data(Qt.ItemDataRole.UserRole)                    

                    # Get the menuname from the command list
                    for i2 in range(len(self.List_Commands)):
                        if CommandName == self.List_Commands[i2][0]:
                            MenuName = self.List_Commands[i2][2]
                # Get the custom menu name
                MenuNameEntered = self.form.CommandTable_RD.item(row, 0).text()

                # Go through the list with all available commands.
                # If the commandText is in this list, get the command name.
                if MenuName.endswith("_ddb") and "dropdownButtons" in self.Dict_RibbonCommandPanel:
                    for DropDownCommand, Commands in self.Dict_RibbonCommandPanel["dropdownButtons"].items():
                        if DropDownCommand == MenuName:
                            CommandName = MenuName
                            for CommandItem in self.List_Commands:
                                if CommandItem[0] == Commands[0][0]:
                                    IconName = CommandItem[1]

                if CommandName == "" and "separator" not in MenuName:
                    return

                # Go through the cells in the row. If checkstate is checked, uncheck the other cells in the row
                for i6 in range(1, self.form.CommandTable_RD.columnCount()):
                    try:
                        CheckState = self.form.CommandTable_RD.item(row, i6).checkState()
                        if CheckState == Qt.CheckState.Checked:
                            if i6 == 1:
                                Size = "small"
                            if i6 == 2:
                                Size = "medium"
                            if i6 == 3:
                                Size = "large"
                        if i6 == 4 and CheckState == Qt.CheckState.Unchecked:
                            Size = "none"
                    except Exception:
                        pass

                Order = []
                for i7 in range(1, self.form.CommandTable_RD.rowCount()):
                    if self.form.CommandTable_RD.item(i7, 0) is not None:
                        try:
                            Order.append(self.form.CommandTable_RD.item(i7, 0).data(Qt.ItemDataRole.UserRole))
                        except Exception:
                            pass

                StandardFunctions.add_keys_nested_dict(
                    self.Dict_RibbonCommandPanel,
                    [
                        "workbenches",
                        WorkBenchName,
                        "toolbars",
                        Toolbar,
                        "order",
                    ],
                )
                StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchName, "toolbars", Toolbar, "commands", CommandName])
                
                self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["order"] = Order
                self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar]["commands"][CommandName] = {
                    "size": Size,
                    "text": MenuNameEntered,
                    "icon": IconName,
                }
            except Exception as e:
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
                continue
        return

    def ReadJson(self, Section="All", JsonFile=""):
        # Open the JsonFile and load the data
        data = {}
        try:
            if JsonFile != "":
                with open(JsonFile, "r") as file:
                    file = open(JsonFile)
                    data = json.load(file)
            else:
                data = self.Dict_RibbonCommandPanel
        except Exception:
            JsonFile = open(Parameters.RIBBON_STRUCTURE_JSON)
            with open(JsonFile, "r") as file:
                file = open(JsonFile)
                data = json.load(file)
                
        # Get all the ignored toolbars
        if Section == "ignoredToolbars" or Section == "All":
            for IgnoredToolbar in data["ignoredToolbars"]:
                self.List_IgnoredToolbars.append(IgnoredToolbar)

        # Get all the icon only toolbars
        if Section == "iconOnlyToolbars" or Section == "All":
            for IconOnly_Toolbar in data["iconOnlyToolbars"]:
                self.List_IconOnly_Toolbars.append(IconOnly_Toolbar)

        # Get all the quick access command
        if Section == "quickAccessCommands" or Section == "All":
            for QuickAccessCommand in data["quickAccessCommands"]:
                self.List_QuickAccessCommands.append(QuickAccessCommand)

        # Get all the ignored workbenches
        if Section == "ignoredWorkbenches" or Section == "All":
            for IgnoredWorkbench in data["ignoredWorkbenches"]:
                if IgnoredWorkbench not in self.List_IgnoredWorkbenches:
                    self.List_IgnoredWorkbenches.append(IgnoredWorkbench)

        # Get all the custom toolbars
        if Section == "customToolbars" or Section == "All":
            try:
                self.Dict_CustomToolbars["customToolbars"] = data["customToolbars"]
            except Exception:
                pass

        # Get all the dropdown buttons
        if Section == "dropdownButtons" or Section == "All":
            try:
                self.Dict_RibbonCommandPanel["dropdownButtons"] = data["dropdownButtons"]
            except Exception:
                pass

        # Get all the new toolbars
        if Section == "newPanels" or Section == "All":
            try:
                self.Dict_NewPanels["newPanels"] = data["newPanels"]
            except Exception:
                pass

        # Get the dict with the customized date for the buttons
        if Section == "workbenches" or Section == "All":
            try:
                self.Dict_RibbonCommandPanel["workbenches"] = data["workbenches"]
            except Exception:
                pass
        return

    def WriteJson(self):
        # get the system language
        # Get the current stylesheet for FreeCAD
        FreeCAD_preferences = App.ParamGet("User parameter:BaseApp/Preferences/General")
        FCLanguage = FreeCAD_preferences.GetString("Language")

        # Create the internal lists
        List_IgnoredToolbars = []
        List_IconOnly_Toolbars = []
        List_QuickAccessCommands = []
        List_IgnoredWorkbenches = []

        # IgnoredToolbars
        ExcludedToolbars = self.ListWidgetItems(self.form.PanelsExcluded_EP)
        for i1 in range(len(ExcludedToolbars)):
            ListWidgetItem: QListWidgetItem = ExcludedToolbars[i1]
            IgnoredToolbar = ListWidgetItem.data(Qt.ItemDataRole.UserRole)
            List_IgnoredToolbars.append(IgnoredToolbar)

        # IconOnly_Toolbars
        for IconOnly_Toolbar in self.List_IconOnly_Toolbars:
            if IconOnly_Toolbar not in List_IconOnly_Toolbars:
                List_IconOnly_Toolbars.append(IconOnly_Toolbar)

        # QuickAccessCommands
        SelectedCommands = self.ListWidgetItems(self.form.CommandsSelected_QC)
        for i2 in range(len(SelectedCommands)):
            ListWidgetItem: QListWidgetItem = SelectedCommands[i2]
            QuickAccessCommand = ListWidgetItem.data(Qt.ItemDataRole.UserRole)
            List_QuickAccessCommands.append(QuickAccessCommand)

        # IgnoredWorkbences
        AvailableWorkbenches = self.ListWidgetItems(self.form.WorkbenchesAvailable_IW)
        for i3 in range(len(AvailableWorkbenches)):
            ListWidgetItem: QListWidgetItem = AvailableWorkbenches[i3]
            IgnoredWorkbench = ListWidgetItem.data(Qt.ItemDataRole.UserRole)
            List_IgnoredWorkbenches.append(IgnoredWorkbench[2])

        # add the various lists to the resulting dict.
        self.Dict_RibbonCommandPanel["language"] = FCLanguage
        self.Dict_RibbonCommandPanel["ignoredToolbars"] = List_IgnoredToolbars
        self.Dict_RibbonCommandPanel["iconOnlyToolbars"] = List_IconOnly_Toolbars
        self.Dict_RibbonCommandPanel["quickAccessCommands"] = List_QuickAccessCommands
        self.Dict_RibbonCommandPanel["ignoredWorkbenches"] = List_IgnoredWorkbenches
        self.Dict_RibbonCommandPanel.update(self.Dict_CustomToolbars)
        self.Dict_RibbonCommandPanel.update(self.Dict_RibbonCommandPanel)
        self.Dict_RibbonCommandPanel.update(self.Dict_NewPanels)
        
        # Write the ignored workbenches to the paramter from FC
        IgnoredWorkbenches_String = ""
        for workbenchName, workbench in Gui.listWorkbenches().items():
            if workbench.MenuText.replace("&", "") in List_IgnoredWorkbenches:
                IgnoredWorkbenches_String = IgnoredWorkbenches_String + "," + workbenchName
        if IgnoredWorkbenches_String.startswith(","): IgnoredWorkbenches_String = IgnoredWorkbenches_String[1:]
        preferences = App.ParamGet("User parameter:BaseApp/Preferences/Workbenches/")
        preferences.SetString("Disabled", IgnoredWorkbenches_String)
        
        OrderString = ""
        SelectedWorkbenches = self.ListWidgetItems(self.form.WorkbenchesSelected_IW)
        for i3 in range(len(SelectedWorkbenches)):
            ListWidgetItem: QListWidgetItem = SelectedWorkbenches[i3]
            OrderString = OrderString + ","+ ListWidgetItem.data(Qt.ItemDataRole.UserRole)[0]
            if OrderString.startswith(","):
                OrderString = OrderString[1:]
            if OrderString.endswith(","):
                OrderString = OrderString[:-1]
                                
        # Store the order for this session
        Parameters.TAB_ORDER = OrderString
        # Save the order to the settings for the Ribbon
        Parameters_Ribbon.Settings.SetStringSetting("TabOrder", OrderString)
        # Update the FreeCAD order as well
        WorkbenchOrderParam = "User parameter:BaseApp/Preferences/Workbenches/"
        App.ParamGet(WorkbenchOrderParam).SetString("Ordered", OrderString)

        # get the path for the Json file
        JsonFile = Parameters.RIBBON_STRUCTURE_JSON

        # create a copy and rename it as a backup if enabled
        if Parameters.ENABLE_BACKUP is True:
            Suffix = datetime.now().strftime("%Y%m%d_%H%M%S")
            BackupName = f"RibbonStructure_{Suffix}.json"
            if os.path.exists(pathBackup) is False:
                os.makedirs(pathBackup)
            BackupFile = os.path.join(pathBackup, BackupName)
            shutil.copy(JsonFile, BackupFile)

        # Writing to sample.json
        with open(JsonFile, "w") as outfile:
            json.dump(self.Dict_RibbonCommandPanel, outfile, indent=4)

        outfile.close()
        return

    def ListWidgetItems(self, ListWidget: QListWidget) -> list:
        items = []
        for x in range(ListWidget.count()):
            items.append(ListWidget.item(x))

        return items

    def AddItem(
        self,
        SourceWidget: QListWidget,
        DestinationWidget: QListWidget,
        ExcludedItems=[],
        CheckIfInList=True,
    ):
        """Move a list item widgtet from one list to another

        Args:
            SourceWidget (QListWidget): _description_
            DestinationWidget (QListWidget): _description_
        """
        Values = SourceWidget.selectedItems()

        # Go through the items
        for Value in Values:
            # Get the item text
            DestinationItem = Value

            IsInList = False
            if CheckIfInList is True:
                for i in range(DestinationWidget.count()):
                    item = DestinationWidget.item(i)
                    if item.data(Qt.ItemDataRole.UserRole) == DestinationItem.data(
                        Qt.ItemDataRole.UserRole
                    ):
                        IsInList = True

            IsExcluded = False
            for ExcludedItem in ExcludedItems:
                if ExcludedItem == DestinationItem.data(Qt.ItemDataRole.UserRole):
                    IsExcluded = True

            # Add the item to the list with current items
            if IsInList is False and IsExcluded is False:
                DestinationWidget.addItem(DestinationItem.clone())

                # Go through the items on the list with items to add.
                for i in range(SourceWidget.count()):
                    # Get the item
                    SourceItem = SourceWidget.item(i)
                    # If the item is not none and the item text is equal to itemText,
                    # remove it from the columns to add list.
                    if SourceItem is not None:
                        if SourceItem.data(
                            Qt.ItemDataRole.UserRole
                        ) == DestinationItem.data(Qt.ItemDataRole.UserRole):
                            SourceWidget.takeItem(i)

        # Update the data with the (text)changed
        self.UpdateData()
        return

    def MoveItem(self, ListWidget: QListWidget, Up: bool = True):
        # Get the current row
        Row = ListWidget.currentRow()
        # remove the current row
        Item = ListWidget.takeItem(Row)
        # Add the just removed row, one row higher on the list
        if Up is True:
            ListWidget.insertItem(Row - 1, Item)
            # Set the moved row, to the current row
            ListWidget.setCurrentRow(Row - 1)
        if Up is False:
            ListWidget.insertItem(Row + 1, Item)
            # Set the moved row, to the current row
            ListWidget.setCurrentRow(Row + 1)

        return

    def MoveItem_CommandTable(self, CommandTable: QTableWidget, Up: bool = True):
        row = CommandTable.currentRow()
        column = CommandTable.currentColumn()
        if Up is False:
            if row < CommandTable.rowCount() - 1:
                CommandTable.insertRow(row + 2)
                for i in range(CommandTable.columnCount()):
                    item = CommandTable.takeItem(row, i)
                    CommandTable.setItem(row + 2, i, item)
                    CommandTable.setCurrentCell(row + 2, column)
                CommandTable.removeRow(row)

        if Up is True:
            if row > 0:
                CommandTable.insertRow(row - 1)
                for i in range(CommandTable.columnCount()):
                    item = CommandTable.takeItem(row + 1, i)
                    CommandTable.setItem(row - 1, i, item)
                    CommandTable.setCurrentCell(row - 1, column)
                CommandTable.removeRow(row + 1)

        # Update the data with the (text)changed
        self.UpdateData()
        return

    def Remove_TableItem(self, CommandTable: QTableWidget, filter: str = ""):
        row = CommandTable.currentRow()
        if filter != "":
            if CommandTable.item(row, 0).text().lower() == "separator":
                CommandTable.removeRow(row)
        else:
            CommandTable.removeRow(row)

        # Get the correct workbench name
        WorkBenchName = self.form.WorkbenchList_RD.currentData(
            Qt.ItemDataRole.UserRole
        )[0]

        # Get the toolbar name
        Toolbar = self.form.PanelOrder_RD.selectedItems()[0].data(Qt.ItemDataRole.UserRole)

        # Define the order based on the order in this table widget
        Order = []
        for i in range(CommandTable.rowCount()):
            try:
                Order.append(CommandTable.item(i, 0)).data(Qt.ItemDataRole.UserRole)
            except Exception:
                pass

        # Add or update the dict for the Ribbon command panel
        StandardFunctions.add_keys_nested_dict(
            self.Dict_RibbonCommandPanel,
            ["workbenches", WorkBenchName, "toolbars", Toolbar, "order"],
        )
        self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][Toolbar][
            "order"
        ] = Order
        
        # Update the data with the (text)changed
        self.UpdateData()

        return

    def List_ReturnCustomToolbars(self):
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

    def List_ReturnCustomToolbars_Global(self):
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

    def Dict_ReturnCustomToolbars(self, WorkBenchName):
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

    def Dict_ReturnCustomToolbars_Global(self):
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
            for ToolBar in self.List_IgnoredToolbars:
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

    def List_ReturnCustomPanel(self, DictPanels: dict, WorkBenchName="Global", PanelDict="customToolbars"):
        Toolbars = []

        if str(WorkBenchName) != "" and WorkBenchName is not None and str(WorkBenchName) != "NoneWorkbench":
            try:
                if PanelDict in DictPanels and WorkBenchName in DictPanels[PanelDict]:
                    for CustomToolbar in DictPanels[PanelDict][WorkBenchName]:
                        if len(DictPanels[PanelDict][WorkBenchName]) > 0:
                            ListCommands = []
                            Commands = DictPanels[PanelDict][WorkBenchName][CustomToolbar]["commands"]
                            WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText
                            if WorkBenchName == "Global":
                                WorkbenchTitle = "Global"

                            for key, value in list(Commands.items()):
                                for i in range(len(self.List_Commands)):
                                    if (self.List_Commands[i][0] == key and self.List_Commands[i][3] == WorkBenchName):
                                        Command = self.List_Commands[i][0]
                                        ListCommands.append(Command)
                                    if (self.List_Commands[i][0] == key and self.List_Commands[i][3] == "Global"):
                                        Command = self.List_Commands[i][0]
                                        ListCommands.append(Command)
                            Toolbars.append([CustomToolbar, WorkbenchTitle, ListCommands, CustomToolbar])

            except Exception:
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI: When loading custom toolbars for {WorkBenchName}, the following error occured:\n{traceback.format_exc()}", "Warning")
                pass

        return Toolbars

    def Dict_AddCustomPanel(self, DictPanels: dict, WorkBenchName="Global", PanelDict="customToolbars"):
        Toolbars = {}

        try:
            if WorkBenchName in DictPanels[PanelDict]:
                for CustomToolbar in DictPanels[PanelDict][WorkBenchName]:
                    ListCommands = []
                    Commands = DictPanels[PanelDict][WorkBenchName][CustomToolbar]["commands"]

                    for key, value in list(Commands.items()):
                        for i in range(len(self.List_Commands)):
                            if self.List_Commands[i][0] is not None and self.List_Commands[i][0].lower() == key.lower():
                                if self.List_Commands[i][3] == WorkBenchName or self.List_Commands[i][3] == "Global":
                                    Command = self.List_Commands[i][0]
                                    ListCommands.append(Command)

                            if value not in self.List_IgnoredToolbars_internal:
                                self.List_IgnoredToolbars_internal.append(f"{value}")

                        Toolbars[CustomToolbar] = ListCommands
        except Exception:
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
            pass

        return Toolbars

    def Dict_AddNewPanel(
        self, DictPanels: dict, WorkBenchName="Global", PanelDict="newPanels"
    ):
        Toolbars = {}

        try:
            for NewPanel in DictPanels[PanelDict][WorkBenchName]:
                ListCommands = []
                Commands = DictPanels[PanelDict][WorkBenchName][NewPanel]

                for commandName in Commands:
                    ListCommands.append(commandName[0])
                Toolbars[NewPanel] = ListCommands

            for NewPanel in DictPanels[PanelDict]["Global"]:
                ListCommands = []
                Commands = DictPanels[PanelDict][WorkBenchName][NewPanel]

                for commandName in Commands:
                    ListCommands.append(commandName[0])
                Toolbars[NewPanel] = ListCommands
        except Exception:
            pass
        return Toolbars

    def List_AddNewPanel(
        self, DictPanels: dict, WorkBenchName="Global", PanelDict="newPanels"
    ):
        Toolbars = []

        if WorkBenchName != "" or WorkBenchName is not None:
            if WorkBenchName != "NoneWorkbench":
                try:
                    if WorkBenchName in DictPanels[PanelDict]:
                        for NewPanel in DictPanels[PanelDict][WorkBenchName]:
                            if ((NewPanel.lower() == str("Views - Ribbon_newPanel").lower()
                                    or NewPanel.lower() == str("Individual views").lower()
                                    or NewPanel == "Views - Ribbon"
                                    or NewPanel == "Views") 
                                    and Parameters.PREFERRED_VIEW == 3
                            ):
                                continue
                            
                            ListCommands = DictPanels[PanelDict][WorkBenchName][NewPanel]
                            if WorkBenchName == "Global":
                                WorkbenchTitle = WorkBenchName
                            else:
                                WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText

                            Toolbars.append(
                                [NewPanel, WorkbenchTitle, ListCommands, NewPanel]
                            )
                except Exception:
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
                    pass
        return Toolbars

    def CheckChanges(self):
        # # Open the JsonFile and load the data
        # JsonFile = open(os.path.join(ConfigDirectory, "RibbonStructure.json"))
        # data = json.load(JsonFile)
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        data = RibbonBar.ribbonStructure

        IsChanged = False
        if "ignoredToolbars" in data:
            if data["ignoredToolbars"] != self.List_IgnoredToolbars:
                IsChanged = True
        if "iconOnlyToolbars" in data:
            if data["iconOnlyToolbars"] != self.List_IconOnly_Toolbars:
                IsChanged = True
        if "quickAccessCommands" in data:
            if (
                data["quickAccessCommands"]
                != self.List_QuickAccessCommands
            ):
                IsChanged = True
        if "ignoredWorkbenches" in data:
            if data["ignoredWorkbenches"] != self.List_IgnoredWorkbenches:
                IsChanged = True
        if "customToolbars" in data:
            if data["customToolbars"] != self.Dict_CustomToolbars["customToolbars"]:
                IsChanged = True
        if "dropdownButtons" in data:
            if data["dropdownButtons"] != self.Dict_RibbonCommandPanel["dropdownButtons"]:
                IsChanged = True
        if "newPanels" in data:
            if data["newPanels"] != self.Dict_NewPanels["newPanels"]:
                IsChanged = True
        if "workbenches" in data:
            if data["workbenches"] != self.Dict_RibbonCommandPanel["workbenches"]:
                IsChanged = True
        
        OrderString = ""
        SelectedWorkbenches = self.ListWidgetItems(self.form.WorkbenchesSelected_IW)
        for i3 in range(len(SelectedWorkbenches)):
            ListWidgetItem: QListWidgetItem = SelectedWorkbenches[i3]
            OrderString = OrderString + ","+ ListWidgetItem.data(Qt.ItemDataRole.UserRole)[0]
            if OrderString.startswith(","):
                OrderString = OrderString[1:]
            if OrderString.endswith(","):
                OrderString = OrderString[:-1]
                                
        # Store the order for this session
        Parameters.TAB_ORDER = OrderString
        WorkbenchOrderParam = "User parameter:BaseApp/Preferences/Workbenches/"
        if OrderString != Parameters.TAB_ORDER or OrderString != WorkbenchOrderParam:
            self.IsChanged = True

        # JsonFile.close()
        self.IsChanged = IsChanged
        return IsChanged

    def SortedPanelList(self, PanelList_RD: list, WorkBenchName):
        try:
            Gui.getWorkbench(WorkBenchName)
        except Exception:
            for item in self.List_Workbenches:
                if item[2] == WorkBenchName:
                    WorkBenchName = item[0]
        
        JsonOrderList = []
        try:
            if (len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"])> 0):
                JsonOrderList = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"]
        except Exception:
            JsonOrderList = PanelList_RD

        def SortList(toolbar):
            if toolbar == "":
                return -1

            position = None
            try:
                position = JsonOrderList.index(toolbar) + 1
            except ValueError:
                position = 999999
                if toolbar.endswith("_custom") or toolbar.endswith("_newPanel"):
                    if Parameters.DEFAULT_PANEL_POSITION_CUSTOM == "Right":
                        position = 999999
                    else:
                        position = 0
            return position

        PanelList_RD.sort(key=SortList)

        return PanelList_RD

    def LoadControls(self, ClearLists=True):
        # Clear all listWidgets
        if ClearLists is True:
            self.form.WorkbenchList_IS.clear()
            self.form.Panels_IS.clear()
            #
            self.form.CommandsAvailable_QC.clear()
            self.form.CommandsSelected_QC.clear()
            #
            self.form.PanelsToExclude_EP.clear()
            self.form.PanelsExcluded_EP.clear()
            #
            self.form.WorkbenchesAvailable_IW.clear()
            self.form.WorkbenchesSelected_IW.clear()
            #
            self.form.PanelAvailable_CP.clear()
            self.form.PanelSelected_CP.clear()
            #
            self.form.WorkbenchList_NP.clear()
            self.form.CommandsAvailable_NP.clear()
            self.form.NewPanel_NP.clear()
            #
            self.form.CommandsAvailable_DDB.clear()
            self.form.NewControl_DDB.clear()
            self.form.ListCategory_DDB.clear()
            #
            self.form.PanelOrder_RD.clear()
            self.form.WorkbenchList_RD.clear()

        # -- Ribbon design tab --
        # Add all workbenches to the ListItem Widget. In this case a dropdown list.
        self.addWorkbenches()
        # Add all toolbars of the selected workbench to the toolbar list(dropdown)
        self.on_WorkbenchList_RD__TextChanged()
        self.on_WorkbenchList_CP__activated(False)

        # -- Excluded toolbars --
        self.ExcludedToolbars()

        # Add all commands to the listboxes with commands
        self.LoadCommands()

        # Add all toolbar to the listboxes for the panels
        self.LoadPanels()
        
        # Load all macro buttons
        self.LoadMacroButtons()
        self.LoadMacroLists()
        self.LoadMacroIcons()

        # -- Form controls
        self.form.UpdateJson.setDisabled(True)
        return

    def FindListWidgetItems(self, Item: QListWidgetItem, List: QListWidget, CompareData=True, CompareText=True):
        result = []
        for i in range(List.count()):
            if (CompareText is True 
                and Item.text() == List.item(i)
                and Item not in result
            ):
                result.append(Item)
            if (CompareData is True 
                and Item.data(Qt.ItemDataRole.UserRole) == List.item(i).data(Qt.ItemDataRole.UserRole)
                and Item not in result
            ):
                result.append(Item)
        
        if len(result) == 0:
            return False
        else:
            return result

    def returnWorkBenchToolbars(self, WorkBenchName):
        wbToolbars = []
        try:
            for ToolbarItem in self.StringList_Toolbars:
                if ToolbarItem[2] == WorkBenchName:
                    wbToolbars.append(ToolbarItem[0])
        except Exception:
            Gui.activateWorkbench(WorkBenchName)
            wbToolbars: list = Gui.getWorkbench(WorkBenchName).listToolbars()
        return wbToolbars

    def returnToolbarCommands(self, WorkBenchName):
        try:
            for item in self.List_Workbenches:
                if item[0] == WorkBenchName:
                    return item[3]
        except Exception:
            Gui.activateWorkbench(WorkBenchName)
            Toolbars = Gui.getWorkbench(WorkBenchName).getToolbarItems()
            return Toolbars

    def returnDropDownCommands(self, command):
        Commands = []
        if command is not None:
            if len(command.getAction()) > 1:
                for i in range(len(command.getAction()) - 1):
                    action = command.getAction()[i]
                    if action is not None and (action.icon() is not None and not action.icon().isNull()):
                        Commands.append([f"{command.getInfo()['name']}, {i}", "actionIcon", action.text(), action.text()])
        return Commands
    
    def ReturnMacroButtons(self, wbToolbars = []):
        # Get the data from the parameters   
        preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
                        
        # Go trough the list
        if "workbenches" in self.Dict_RibbonCommandPanel:
            for WorkBenchItem in self.Dict_RibbonCommandPanel["workbenches"] :
                if "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]:
                    for ToolBar in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"]:
                        if ("commands" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]
                            and len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["commands"]) > 0
                        ):
                            for CommandName in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["commands"]:
                                if CommandName in preferences.GetGroups():
                                    StandardFunctions.add_keys_nested_dict(wbToolbars, [ToolBar], default=[])
                                    if type(wbToolbars[ToolBar]) is list:
                                        wbToolbars[ToolBar].append(CommandName)
                                    
        return wbToolbars

    def ReturnCommandIcon(self, CommandName: str, pixmap: str = "") -> QIcon:
        """_summary_

        Args:
            CommandName (str): Name of the command
            pixmap (str, optional): Add a pixmap as backup. Defaults to "".

        Returns:
            QIcon: the command icon.
        """
        if CommandName is None or CommandName == "":
            return None

        # Define an empty icon
        Icon = QIcon()
        if os.path.exists(CommandName):
            Icon.addPixmap(QPixmap(CommandName))
        # Try to get the icon from the icon list first. This list is created on load and is the fasted to read
        for item in self.List_CommandIcons:
            if item[0] is not None and CommandName in item[0]:
                Icon = item[1]
                return Icon
            if (str(CommandName).endswith("_ddb") and "dropdownButtons" in self.Dict_RibbonCommandPanel):
                for (DropDownCommand, Commands) in self.Dict_RibbonCommandPanel["dropdownButtons"].items():
                    if DropDownCommand == CommandName and Commands[0][0] == item[0]:
                        Icon = item[1]

        # If the icon is still empty, try to get the icon from file
        if Icon is None or (Icon is not None and Icon.isNull()):
            FreeCAD_Icons = os.path.abspath(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons"))
            for root, dirs, files in os.walk(FreeCAD_Icons):
                for fileName in files:
                    if CommandName in fileName:
                        Icon = QIcon()
                        Icon.addPixmap(QPixmap(os.path.join(root, fileName)))
                        # Add the icons to open the dialog faster a second time
                        item = [CommandName, Icon]
                        self.List_CommandIcons.append(item)
                        
                        # Print a message when debug mode is enabled
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI: {fileName} created from resources")
                        return Icon

                    if (str(CommandName).endswith("_ddb") and "dropdownButtons" in self.Dict_RibbonCommandPanel):
                        for (DropDownCommand,Commands) in self.Dict_RibbonCommandPanel["dropdownButtons"].items():
                            for CommandItem in self.List_Commands:
                                if DropDownCommand == CommandName and Commands[0][0] in fileName:
                                    Icon.addPixmap(QPixmap(os.path.join(root, fileName)))
                                    # Add the icons to open the dialog faster a second time
                                    item = [CommandName, Icon]
                                    self.List_CommandIcons.append(item)
                                    
                                    # Print a message when debug mode is enabled
                                    if Parameters.DEBUG_MODE:
                                        StandardFunctions.Print(f"Ribbon UI: {fileName} created from resources")
                                    return Icon
                                   
            # If the icon is still empty, try to get it from FreeCAD. This will only work with loaded workbenches.
            # Therefore this is the last resort
            if Icon is None or (Icon is not None and Icon.isNull()):
                # Get the standard pixmap, if a pixmap is not provided
                if pixmap == "":
                    pixmap = StandardFunctions.CommandInfoCorrections(CommandName)["pixmap"]
                Icon = StandardFunctions.returnQiCons_Commands(CommandName, pixmap)
                if (str(CommandName).endswith("_ddb") and "dropdownButtons" in self.Dict_RibbonCommandPanel):
                        for (DropDownCommand,Commands) in self.Dict_RibbonCommandPanel["dropdownButtons"].items():
                            if DropDownCommand == CommandName:
                                pixmap = StandardFunctions.CommandInfoCorrections(Commands[0][0])["pixmap"]
                                Icon = StandardFunctions.returnQiCons_Commands(Commands[0][0], pixmap)
                                # Add the icons to open the dialog faster a second time
                                item = [Commands[0][0], Icon]
                                self.List_CommandIcons.append(item)
                                
                                if Parameters.DEBUG_MODE:
                                    StandardFunctions.Print(f"Ribbon UI: Icon for {Commands[0][0]} retrieved from FreeCAD")
                                return Icon

                if Icon is None or (Icon is not None and Icon.isNull()):
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"An icon retrieved from data file for '{CommandName}'")
                    DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")

                    if os.path.exists(DataFile) is True:
                        Data = {}
                        # read ribbon structure from JSON file
                        with open(DataFile, "r") as file:
                            Data.update(json.load(file))
                        file.close()
                        try:
                            # Load the lists for the deserialized icons
                            for IconItem in Data["Command_Icons"]:
                                # This works only for FreeCAD Commands
                                if CommandName == IconItem[0]:
                                    Icon: QIcon = (
                                        Serialize_Ribbon.deserializeIcon(
                                            IconItem[1]
                                        )
                                    )
                                    # Print a message when debug mode is enabled
                                    if Parameters.DEBUG_MODE:
                                        StandardFunctions.Print(f"Ribbon UI: Icon for {CommandName} retrieved from data file")
                                    
                                    # Add the icons to open the dialog faster a second time
                                    item = [IconItem[0], Icon]
                                    self.List_CommandIcons.append(item)
                                    
                                    return Icon
                        except Exception:
                            if Parameters.DEBUG_MODE is True:
                                StandardFunctions.Print(f"Trying the get an icon for {CommandName}\n{traceback.format_exc()}", "Warning",)
                            pass
        if Icon is None or (Icon is not None and Icon.isNull()):
            Icon = None
        return Icon

    def ReturnWorkbenchIcon(self, WorkBenchName: str, pixmap: str = "") -> QIcon:
        """_summary_

        Args:
            CommandName (str): Name of the command
            pixmap (str, optional): Add a pixmap as backup. Defaults to "".

        Returns:
            QIcon: the command icon.
        """
        icon = QIcon()
        for item in self.List_WorkBenchIcons:
            if item[0] == WorkBenchName:
                icon = item[1]
                return icon
        if icon is None or (icon is not None and icon.isNull()):
            workbench = Gui.getWorkbench(WorkBenchName)
            icon = QIcon(workbench.Icon)
            return icon
        if icon is None or (icon is not None and icon.isNull()):
            if pixmap != "":
                icon = Gui.getIcon(pixmap)
                return icon
        return icon

    def FilterCommands_SearchBar(
        self,
        ListWidget_Commands: QListWidget,
        SearchBar: QLineEdit,
        DestinationWidget: QListWidget,
        ListWidget_WorkBenches: QListWidget,
        SingleCommandsOnly = False,
    ):
        # Get the text in the searchbar as lower case. (This makes it not sensitive for Upper or lower cases)
        SearchbarText = SearchBar.text().replace(" ", "").lower()

        # Clear the listwidget
        ListWidget_Commands.clear()

        if (ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole) != "All")  or SearchbarText != "":
            ShadowList = []  # List to add the commands and prevent duplicates
            for ToolbarCommand in self.List_Commands:
                CommandName = ToolbarCommand[0]
                if CommandName is None:
                    continue
                           
                WorkBenchName = ToolbarCommand[3]
                MenuNameTranslated = ToolbarCommand[2].replace("&", "")  # Not translated
                if len(ToolbarCommand) == 5:
                    MenuNameTranslated = ToolbarCommand[4].replace("&", "")  # Translated
                # Remove numbers from dropdown child commands
                if MenuNameTranslated.split(" ")[0].isdigit() is True:
                    MenuNameTranslated = MenuNameTranslated.split(" ")[1]
                # Remove any suffix from the menuname
                if CommandName.endswith("_ddb"):
                    MenuNameTranslated = CommandName.replace("_ddb", "")

                # If the command is from an ignored workbench, skip it         
                WorkbenchTitle = ""
                try:
                    WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText
                except Exception:
                    pass
                if WorkBenchName in self.List_IgnoredWorkbenches or WorkbenchTitle in self.List_IgnoredWorkbenches:
                    continue
                
                # Check if there are custom names and use that
                if ("workbenches" in self.Dict_RibbonCommandPanel 
                    and WorkBenchName in self.Dict_RibbonCommandPanel["workbenches"] 
                    and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]
                ):
                    for ToolBar in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]:
                        if("commands" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]
                            and len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"]) > 0
                        ):
                            for CommandName_2 in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"]:
                                if (CommandName == CommandName_2 
                                    and "text" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]
                                    and self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"] != ""
                                    and self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"] != MenuNameTranslated
                                ):
                                    MenuNameTranslated = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"]
                
                if MenuNameTranslated != "":                
                    if (
                        SearchbarText != ""
                        and SearchbarText in MenuNameTranslated.lower()
                    ) or SearchbarText == "":
                        if CommandName not in ShadowList:
                            try:
                                if (
                                    WorkBenchName != "Global"
                                    and WorkBenchName != "General"
                                    and WorkBenchName != "Standard"
                                    and WorkBenchName != "All"
                                    and WorkBenchName != "Macro"
                                    and WorkBenchName != ""
                                ):
                                    WorkbenchTitle = Gui.getWorkbench(
                                        WorkBenchName
                                    ).MenuText
                                else:
                                    WorkbenchTitle = WorkBenchName
                            except Exception as e:
                                if Parameters.DEBUG_MODE is True:
                                        StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
                                return
                            try:
                                if (
                                    ListWidget_WorkBenches is not None and
                                    WorkbenchTitle
                                    == ListWidget_WorkBenches.currentData(
                                        Qt.ItemDataRole.UserRole
                                    )[2]
                                    or ListWidget_WorkBenches.currentText() == translate("FreeCAD Ribbon", "All")
                                ):
                                    # Define a new ListWidgetItem.
                                    Icon = QIcon()
                                    Icon = self.ReturnCommandIcon(CommandName)
                                    
                                    # Get the data from the parameters if it is a macro button or a dropdown with the first command a macro button
                                    pixMap = ""
                                    FirstCommand = CommandName
                                    # If the command is a dropdown button, use its first command as an icon
                                    if CommandName.endswith("_ddb"):
                                        FirstCommand = self.Dict_RibbonCommandPanel["dropdownButtons"][CommandName][0][0]
                                    if FirstCommand.startswith("Std_Macro" or (FirstCommand != "" and isDDB)):
                                        preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
                                        if FirstCommand in preferences.GetGroups():
                                            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{FirstCommand}")
                                            
                                            # Get the command info
                                            if CommandName.startswith("Std_Macro"):
                                                MenuNameTranslated = preferences.GetString("Menu")
                                            pixMap = preferences.GetString("Pixmap")
                                            
                                            # Set the icon
                                            Icon = self.ReturnCommandIcon(pixMap)
                                            if Icon is None or (Icon is not None and Icon.isNull()):                                                
                                                Icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))

                                    # Define a new ListWidgetItem.
                                    ListWidgetItem = QListWidgetItem()
                                    ListWidgetItem.setText(MenuNameTranslated)
                                    ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
                                    
                                    if Icon is not None and Icon.isNull() is False:
                                        Allow = False
                                        if SingleCommandsOnly is True:
                                            command = Gui.Command.get(CommandName)
                                            if command is not None and len(command.getAction()) == 1:
                                                Allow = True
                                            
                                        if SingleCommandsOnly is False or (SingleCommandsOnly is True and Allow is True):
                                            # Check if there is an Icon. if not add a replacement
                                            if Icon.pixmap(64,64).toImage().bytesPerLine() < 256:
                                                # Icon = Gui.getIcon("preferences-workbenches")
                                                # ListWidgetItem.setIcon(Icon)
                                                continue
                                            
                                            ListWidgetItem.setIcon(Icon)
                                            ListWidgetItem.setToolTip(
                                                CommandName
                                            )  # Use the tooltip to store the actual command.
                                            
                                            # Add the ListWidgetItem to the correct ListWidget
                                            IsInList = False
                                            for i in range(DestinationWidget.count()):
                                                item = DestinationWidget.item(i)
                                                if item.data(
                                                    Qt.ItemDataRole.UserRole
                                                ) == ListWidgetItem.data(Qt.ItemDataRole.UserRole):
                                                    IsInList = True
                                            if IsInList is False:
                                                if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                                    ListWidget_Commands.addItem(ListWidgetItem.clone())
                                                # Add the commandName to the shadowList
                                                ShadowList.append(CommandName)
                                    if Icon.isNull() or Icon is None:
                                        if Parameters.DEBUG_MODE is True:
                                            StandardFunctions.Print(f"Ribbon UI: {CommandName} has no icon!", "Warning")
                                        
                            except Exception:
                                continue           
                                     
        if (ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole) == "All") and SearchbarText == "":
             # Go through the stored listwidget items and add them to the listwidget
            for item in self.listWidgetItems_NP:
                Allow = False
                CommandName = item.data(Qt.ItemDataRole.UserRole)
                if SingleCommandsOnly is True:                    
                    command = Gui.Command.get(CommandName)
                    if command is not None and len(command.getAction()) == 1:
                        Allow = True
                if SingleCommandsOnly is False or (SingleCommandsOnly is True and Allow is True) or CommandName.startswith("Std_Macro"):   
                    try:   
                        ListWidget_Commands.addItem(item.clone()) 
                    except Exception:
                        pass
            
            # Create a new list with a clone of each of the items
            listWidgetItems_NP = []
            listWidgetItems_DDB = []
            listWidgetItems_QC = []
            for item in self.listWidgetItems_NP:     
                try:                       
                    listWidgetItems_NP.append(item.clone())
                    CommandName = item.data(Qt.ItemDataRole.UserRole)
                    command = Gui.Command.get(CommandName)
                    if (command is not None and len(command.getAction()) == 1) or CommandName.startswith("Std_Macro"):
                        listWidgetItems_DDB.append(item.clone())
                        listWidgetItems_QC.append(item.clone())
                except Exception:
                    pass
            # replace the stored listwidget items with the new list                      
            self.listWidgetItems_NP = listWidgetItems_NP
            self.listWidgetItems_DDB = listWidgetItems_DDB
            self.listWidgetItems_QC = listWidgetItems_QC
            
        return

    def FilterCommands_ListCategory(
        self,
        ListWidget_Commands: QListWidget,
        ListWidget_WorkBenches: QListWidget,
        SearchBar: QLineEdit,
        SingleCommandsOnly = False,
    ):
        if (
            ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole) is None
            and ListWidget_WorkBenches.currentText() != translate("FreeCAD Ribbon", "All")
            and ListWidget_WorkBenches.currentText() != translate("FreeCAD Ribbon", "Standard")
            and ListWidget_WorkBenches.currentText() != translate("FreeCAD Ribbon", "Global")
        ):
            return

        # Get the text in the searchbar as lower case. (This makes it not sensitive for Upper or lower cases)
        SearchbarText = SearchBar.text().lower()

        # Clear the listwidget
        ListWidget_Commands.clear()

        if (ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole) != "All"):
            ShadowList = []  # List to add the commands and prevent duplicates
            for ToolbarCommand in self.List_Commands:
                CommandName = ToolbarCommand[0]
                if CommandName is None:
                    continue
                          
                WorkBenchName = ToolbarCommand[3]
                MenuNameTranslated = ToolbarCommand[2].replace("&", "")  # Not transleted!
                if len(ToolbarCommand) == 5:
                    MenuNameTranslated = ToolbarCommand[4].replace("&", "")  # Translated
                # Remove numbers from dropdown child commands
                if MenuNameTranslated.split(" ")[0].isdigit() is True:
                    MenuNameTranslated = MenuNameTranslated.split(" ")[1]
                # Remove any suffix frp, the menuname
                if CommandName.endswith("_ddb"):
                    MenuNameTranslated = CommandName.replace("_ddb", "")
                    
                # If the command is from an ignored workbench, skip it         
                WorkbenchTitle = ""
                try:
                    WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText
                except Exception:
                    pass
                if WorkBenchName in self.List_IgnoredWorkbenches or WorkbenchTitle in self.List_IgnoredWorkbenches:
                    continue
                
                # Check if there are custom names and use that
                if ("workbenches" in self.Dict_RibbonCommandPanel 
                    and WorkBenchName in self.Dict_RibbonCommandPanel["workbenches"] 
                    and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]
                ):
                    for ToolBar in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]:
                        if("commands" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]
                            and len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"]) > 0
                        ):
                            for CommandName_2 in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"]:
                                if (CommandName == CommandName_2 
                                    and "text" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]
                                    and self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"] != ""
                                    and self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"] != MenuNameTranslated
                                ):
                                    MenuNameTranslated = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][CommandName]["text"]

                if MenuNameTranslated != "":            
                    if (
                        SearchbarText != ""
                        and SearchbarText in MenuNameTranslated.lower()
                    ) or SearchbarText == "":       
                        if (
                            ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole)
                            != "All"
                        ):
                            if (
                                CommandName not in ShadowList
                                and WorkBenchName != "Global"
                                and WorkBenchName != "General"
                                and WorkBenchName != "Standard"
                                and WorkBenchName != "Macro"
                                and WorkBenchName != ""
                            ):
                                try:
                                    WorkbenchTitle = Gui.getWorkbench(
                                        WorkBenchName
                                    ).MenuText
                                except Exception as e:
                                    if Parameters.DEBUG_MODE is True:
                                        StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
                                    return
                                if (
                                    ListWidget_WorkBenches.currentData(
                                        Qt.ItemDataRole.UserRole
                                    ) is not None and
                                    WorkbenchTitle
                                    == ListWidget_WorkBenches.currentData(
                                        Qt.ItemDataRole.UserRole
                                    )[2]
                                ):
                                    # Define a new ListWidgetItem.
                                    Icon = QIcon()
                                    Icon = self.ReturnCommandIcon(CommandName)

                                    Text = MenuNameTranslated
                                    ListWidgetItem = QListWidgetItem()
                                    ListWidgetItem.setText(Text)
                                    ListWidgetItem.setData(
                                        Qt.ItemDataRole.UserRole, CommandName
                                    )                     
                                    
                                    if Icon is not None and Icon.isNull() is False:
                                        Allow = False
                                        if SingleCommandsOnly is True:
                                            command = Gui.Command.get(CommandName)
                                            if command is not None and len(command.getAction()) == 1:
                                                Allow = True
                                            
                                        if SingleCommandsOnly is False or (SingleCommandsOnly is True and Allow is True):
                                            # Check if there is an Icon. if not add a replacement
                                            if Icon.pixmap(64,64).toImage().bytesPerLine() < 256:
                                                # Icon = Gui.getIcon("preferences-workbenches")
                                                # ListWidgetItem.setIcon(Icon)      
                                                continue  
                                            
                                            ListWidgetItem.setIcon(Icon)
                                            ListWidgetItem.setToolTip(
                                                CommandName
                                            )  # Use the tooltip to store the actual command.

                                            # Add the ListWidgetItem to the correct ListWidget
                                            if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                                ListWidget_Commands.addItem(ListWidgetItem.clone())
                                            # Add the commandname to the shadow list
                                            ShadowList.append(CommandName)
                        if (
                            WorkBenchName == "Standard" and
                            ListWidget_WorkBenches.currentText() == translate("FreeCAD Ribbon", "Standard")
                        ):                        
                            # Define a commandname for the icon
                            Icon = QIcon()
                            Icon = self.ReturnCommandIcon(CommandName=CommandName)
                                                    
                            Text = MenuNameTranslated
                            ListWidgetItem = QListWidgetItem()
                            ListWidgetItem.setText(Text)
                            ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
                            if Icon is not None:
                                ListWidgetItem.setIcon(Icon)
                            ListWidgetItem.setToolTip(
                                CommandName
                            )  # Use the tooltip to store the actual command.

                            if Icon is not None and Icon.isNull() is False:
                                Allow = False
                                if SingleCommandsOnly is True:
                                    command = Gui.Command.get(CommandName)
                                    if command is not None and len(command.getAction()) == 1:
                                        Allow = True
                                    
                                if SingleCommandsOnly is False or (SingleCommandsOnly is True and Allow is True):
                                    # Check if there is an Icon. if not add a replacement
                                    if Icon.pixmap(64,64).toImage().bytesPerLine() < 256:
                                        # Icon = Gui.getIcon("preferences-workbenches")
                                        # ListWidgetItem.setIcon(Icon)
                                        continue
                            
                                if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                    ListWidget_Commands.addItem(ListWidgetItem.clone())
                                ShadowList.append(CommandName)
                        
                        if WorkBenchName == "Global" and ListWidget_WorkBenches.currentText() == translate("FreeCAD Ribbon", "Global"):                                          
                            # Define a commandname for the icon
                            Icon = QIcon()
                            Icon = self.ReturnCommandIcon(CommandName=CommandName)
                                                    
                            Text = MenuNameTranslated
                            ListWidgetItem = QListWidgetItem()
                            ListWidgetItem.setText(Text)
                            ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
                            if Icon is not None:
                                ListWidgetItem.setIcon(Icon)
                            ListWidgetItem.setToolTip(
                                CommandName
                            )  # Use the tooltip to store the actual command.

                            if Icon is not None and Icon.isNull() is False:
                                Allow = False
                                if SingleCommandsOnly is True:
                                    command = Gui.Command.get(CommandName)
                                    if command is not None and len(command.getAction()) == 1:
                                        Allow = True
                                    
                                if SingleCommandsOnly is False or (SingleCommandsOnly is True and Allow is True):
                                    # Check if there is an Icon. if not add a replacement
                                    if Icon.pixmap(64,64).toImage().bytesPerLine() < 256:
                                        # Icon = Gui.getIcon("preferences-workbenches")
                                        # ListWidgetItem.setIcon(Icon)
                                        continue
                                
                                    if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                            ListWidget_Commands.addItem(ListWidgetItem.clone())
                                    ShadowList.append(CommandName)
                                
                        if WorkBenchName == "Macro" and ListWidget_WorkBenches.currentText() == translate("FreeCAD Ribbon", "Macro buttons"):
                            # Get the data from the parameters   
                            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
                            if CommandName in preferences.GetGroups():
                                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{CommandName}")                            
                                # Get the command info
                                menuText = preferences.GetString("Menu")
                                pixMap = preferences.GetString("Pixmap")

                                # Create a listwidget item
                                ListWidgetItem = QListWidgetItem()
                                ListWidgetItem.setText(menuText)
                                ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
                                # Set the icon
                                Icon = self.ReturnCommandIcon(pixMap)
                                if Icon is None or (Icon is not None and Icon.isNull()):
                                    Icon = QIcon()
                                    Icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))
                                if Icon is not None and Icon.isNull() is False:
                                    ListWidgetItem.setIcon(Icon)
                                ListWidgetItem.setData(Qt.ItemDataRole.UserRole, CommandName)
                                ListWidgetItem.setToolTip(CommandName)

                                # Add the listwidget item has an icon, add it
                                if Icon is not None and Icon.isNull() is False:
                                    Allow = False
                                    if SingleCommandsOnly is True:
                                        command = Gui.Command.get(CommandName)
                                        if command is not None and len(command.getAction()) == 1:
                                            Allow = True
                                        
                                    if SingleCommandsOnly is False or (SingleCommandsOnly is True and Allow is True):
                                        # Check if there is an Icon. if not add a replacement
                                        if Icon.pixmap(64,64).toImage().bytesPerLine() < 256:
                                            # Icon = Gui.getIcon("preferences-workbenches")
                                            # ListWidgetItem.setIcon(Icon)
                                            continue
                                        
                                        if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                            ListWidget_Commands.addItem(ListWidgetItem.clone())
                                        ShadowList.append(CommandName)

        if (ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole) == "All"):
           # Go through the stored listwidget items and add them to the listwidget
            for item in self.listWidgetItems:
                Allow = False
                if SingleCommandsOnly is True:
                    CommandName = item.data(Qt.ItemDataRole.UserRole)
                    command = Gui.Command.get(CommandName)
                    if command is not None and len(command.getAction()) == 1:
                        Allow = True
                if SingleCommandsOnly is False or (SingleCommandsOnly is True and Allow is True):      
                    try:
                        ListWidget_Commands.addItem(item.clone())
                    except Exception:
                        pass 
            
            # Create a new list with a clone of each of the items
            listWidgetItems = []
            listWidgetItems_DDB = []
            listWidgetItems_QC = []
            for item in self.listWidgetItems:    
                try:                        
                    listWidgetItems.append(item.clone())
                    commandName = item.data(Qt.ItemDataRole.UserRole)
                    command = Gui.Command.get(commandName)
                    if command is not None and len(command.getAction()) == 1:
                        listWidgetItems_DDB.append(item.clone())
                        listWidgetItems_QC.append(item.clone())
                except Exception:
                    pass
            # replace the stored listwidget items with the new list                      
            self.listWidgetItems = listWidgetItems
            self.listWidgetItems_DDB = listWidgetItems_DDB
            self.listWidgetItems_QC = listWidgetItems_QC

        return

    def CreateRibbonStructure_WB(self, WorkBenchName="All", Size="small"):
        # Define a list for the workbenchName
        ListWorkbenches = []

        # If WorkBenchName is "all", add all workbench names to the list.
        # If not, add only the workbench name to the list.
        if WorkBenchName == "All":
            for WorkBenchItem in self.List_Workbenches:
                ListWorkbenches.append(WorkBenchItem[0])
        else:
            ListWorkbenches = [WorkBenchName]

        # Go trough the list
        for WorkBenchItem in ListWorkbenches:
            if ("workbenches" in self.Dict_RibbonCommandPanel 
                and WorkBenchItem in self.Dict_RibbonCommandPanel["workbenches"] 
                and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]
            ):
                for ToolBar in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"]:
                    if ("commands" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]
                        and len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["commands"]) > 0
                    ):
                        for CommandName in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["commands"]:
                            StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchItem, "toolbars", ToolBar, "commands", CommandName, "size"], endEmpty=True)
                            self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["commands"][CommandName]["size"] = Size
        return

    def CreateRibbonStructure_Panels(self, PanelName="all", Size="small"):
        # Define a list for the workbenchName
        ListPanels = []
        ListWorkbenches = []
        
        # Create list of workbenches
        for WorkBenchItem in self.List_Workbenches:
            ListWorkbenches.append(WorkBenchItem[0])

        # If PanelName is "all", add all panelNames names to the list.
        # If not, add only the workbench name to the list.
        if PanelName == "all":
            for ToolbarItem in self.StringList_Toolbars:
                ListPanels.append(ToolbarItem[0])
        else:
            for ToolbarItem in self.StringList_Toolbars:
                if ToolbarItem[0].lower() == PanelName.lower():
                    ListPanels.append(ToolbarItem[0])
                    
        # Go trough the list
        for WorkBenchItem in ListWorkbenches:
            if ("workbenches" in self.Dict_RibbonCommandPanel 
                and WorkBenchItem in self.Dict_RibbonCommandPanel["workbenches"] 
                and "toolbars" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]
            ):
                for ToolbarItem in ListPanels:
                    for ToolBar in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"]:
                        if (ToolbarItem.lower() == ToolBar.lower()
                            and "commands" in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]
                            and len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["commands"]) > 0
                        ):
                            for CommandName in self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["commands"]:
                                StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchItem, "toolbars", ToolBar, "commands", CommandName, "size"], endEmpty=True)
                                self.Dict_RibbonCommandPanel["workbenches"][WorkBenchItem]["toolbars"][ToolBar]["commands"][CommandName]["size"] = Size
                                
        return

    def loadAllWorkbenches(self, AutoHide=True, HideOnly=False, FinishMessage="", progressBar: QProgressBar = None, maximum = 0):        
        if HideOnly is False:
            activeWorkbench = Gui.activeWorkbench().name()
            progressBar.show()
            lst = Gui.listWorkbenches()
            progressBar.setMaximum(len(lst) - 1 + maximum)
            for i, wb in enumerate(lst):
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
                try:
                    Gui.activateWorkbench(wb)
                except Exception:
                    pass
            if FinishMessage != "":
                print(FinishMessage)
            Gui.activateWorkbench(activeWorkbench)
        if AutoHide is True or HideOnly is True:
            progressBar.close()

    # endregion---------------------------------------------------------------------------------------


class EventInspector_Ribbon_4(QObject):
    form = None

    def __init__(self, parent):
        self.form = parent
        super(EventInspector_Ribbon_4, self).__init__(parent)

    def eventFilter(self, obj, event):
        import FCBinding

        # Show the mainwindow after the application is activated
        if event.type() == QEvent.Type.Close:
            # self.closeSignal.emit()
            mw = Gui.getMainWindow()
            RibbonBar: FCBinding.ModernMenu = mw.findChild(
                FCBinding.ModernMenu, "Ribbon"
            )
            self.EnableRibbonToolbarsAndMenus(RibbonBar=RibbonBar)
            return False

        if event.type() == QEvent.Type.WindowStateChange:
            # self.closeSignal.emit()
            mw = Gui.getMainWindow()
            if self.form.windowState() == Qt.WindowState.WindowMinimized:
                RibbonBar: FCBinding.ModernMenu = mw.findChild(
                    FCBinding.ModernMenu, "Ribbon"
                )
                self.EnableRibbonToolbarsAndMenus(RibbonBar=RibbonBar)
            else:
                RibbonBar: FCBinding.ModernMenu = mw.findChild(
                    FCBinding.ModernMenu, "Ribbon"
                )
                self.DisableRibbonToolbarsAndMenus(RibbonBar=RibbonBar)
            return False

        return False

    def EnableRibbonToolbarsAndMenus(self, RibbonBar):
        RibbonBar.rightToolBar().setEnabled(True)
        RibbonBar.quickAccessToolBar().setEnabled(True)
        RibbonBar.applicationOptionButton().setEnabled(True)
        RibbonBar.DesignMenuLoaded = False
        Gui.updateGui()
        return

    def DisableRibbonToolbarsAndMenus(self, RibbonBar):
        RibbonBar.rightToolBar().setDisabled(True)
        RibbonBar.quickAccessToolBar().setDisabled(True)
        RibbonBar.applicationOptionButton().setDisabled(True)
        RibbonBar.DesignMenuLoaded = True
        Gui.updateGui()
        return


def main():
    # Get the form
    Dialog = LoadDialog().form
    # Show the form
    Dialog.show()

    return
