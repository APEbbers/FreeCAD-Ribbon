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
import FreeCAD as App  # pyright: ignore[reportMissingModuleSource]
import FreeCADGui as Gui  # pyright: ignore[reportMissingModuleSource]
import os

from PySide.QtCore import Qt, SIGNAL, Signal, QObject, QThread, QSize, QEvent, QEventLoop, QTimer, QMimeData
from PySide.QtWidgets import (
    QTabWidget,
    QSlider,
    QSpinBox,
    QCheckBox,
    QComboBox,
    QLabel,
    QDialogButtonBox,
    QApplication,
    QPushButton,
    QDialog,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
    QToolBar,
    QToolButton,
    QDockWidget,
    QSizePolicy,
    QGridLayout,
    QHBoxLayout,
    QTableWidget,
    QAbstractScrollArea,
    QAbstractItemView,    
)
from PySide.QtGui import QIcon, QPixmap, QDragEnterEvent, QDragLeaveEvent, QDropEvent, QCursor, QKeyEvent, QKeySequence, QDrag

import sys
import json
from datetime import datetime, timedelta
from functools import partial
import Standard_Functions_Ribbon as StandardFunctions
from Standard_Functions_Ribbon import CommandInfoCorrections, QScopedCursorOverride, contextManager
import Parameters_Ribbon
from Parameters_Ribbon import Parameters
import Serialize_Ribbon
import CacheFunctions
import FCBinding
from CustomWidgets import QuickAccessToolButton, CustomControls
import StyleMapping_Ribbon
import webbrowser
import traceback
import subprocess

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
import AddCommands_ui as AddCommands_ui

# Define the translation
translate = App.Qt.translate

 # Get the main window from FreeCAD
mw = Gui.getMainWindow()

# Define a timer
Timer = mw.findChild(QTimer, "Timer_1")
if Timer is None:
    Timer = QTimer(mw)
Timer.setObjectName("Timer_1")

class LoadDialog(AddCommands_ui.Ui_Dialog):
    ReproAdress: str = "" 
    # Create a list for the commands
    List_Commands = []
    # Create a dict for the dropdownbuttons and newPanels
    Dict_DropDownButtons = {}
    Dict_NewPanels = {}
    # Create the lists for the deserialized icons
    List_CommandIcons = []
    List_WorkBenchIcons = []
    
    # Create lists for the several list in the json file.
    List_IgnoredToolbars = []
    List_IconOnly_Toolbars = []
    List_QuickAccessCommands = []
    List_IgnoredWorkbenches = []
    Dict_RibbonCommandPanel = {}
    Dict_CustomToolbars = {}
    Dict_DropDownButtons = {}
    Dict_NewPanels = {}

    # Create a variable to state if the dialog is closed or not
    DialogClosed = False
    
    # Create a dict for the workbench
    workBenchDict = {}
    
    # Create varables for the current workbench title and name
    CurrentWorkBenchTitle = None
    CurrentWorkBenchName = None
    
    # Create a tomporary list for newly added dropdown buttons
    newDDBList = []
    
    # Create a list for all listwidget items. Used to switch filters to "All"
    listWidgetItems_NP = []
    listWidgetItems_DDB = []
    
    isLoaded = False
    okClicked = False
            
    def __init__(self, IconList, ribbonStructure, parent = None):
        super(LoadDialog, self).__init__()
                 
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        QApplication.processEvents(QEventLoop.ProcessEventsFlag.AllEvents)

        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
        
        self.List_CommandIcons = IconList
        self.List_IgnoredWorkbenches = ribbonStructure["ignoredWorkbenches"]
        self.Dict_RibbonCommandPanel = ribbonStructure
    
        # # this will create a Qt widget from our ui file
        self.form = Gui.PySideUic.loadUi(os.path.join(pathUI, "AddCommands.ui"))
        # Set its title
        self.form.setWindowTitle(translate("FreeCAD Ribbon", "Add or remove buttons"))
        self.form.setAcceptDrops(True)
        self.form.setModal(False)
        
        # Install an event filter to catch events from the main window and act on it.
        self.form.installEventFilter(EventInspector_Ribbon_2(self.form))
        
        # Set the timer to activate the buttons and keep them activated
        Timer.timeout.connect(RibbonBar.activateButtons)
        Timer.start(100)
        
        # set all widgets on the form to not accepting drops
        self.form.CommandsAvailable_NP.setAcceptDrops(False)
        self.form.SearchBar_NP.setAcceptDrops(False)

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
        
        # Get the style from the main window and use it for this form
        palette = mw.palette()
        self.form.setPalette(palette)
        Style = mw.style()
        self.form.setStyle(Style)

        # Position the dialog in front of FreeCAD
        centerPoint = mw.geometry().center()
        Rectangle = self.form.frameGeometry()
        Rectangle.moveCenter(centerPoint)
        delta = 0
        if RibbonBar.frameGeometry().bottomLeft().y() > Rectangle.topLeft().y():
            delta = RibbonBar.frameGeometry().bottomLeft().y() - Rectangle.topLeft().y()
        self.form.move(Rectangle.topLeft().x(), Rectangle.topLeft().y() + delta)
        
        # add a stylesheet entry for the hover color for menus
        StyleSheet_Addition = (
            "QMenu::item:selected, QMenu::menuAction:selected, QMenuBar::item:selected, QComboBox::item:selected, QListView::item:hover, QListView::item:selected {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
            + ";}"
        )
        StyleSheet = self.form.styleSheet() + StyleSheet_Addition
        self.form.setStyleSheet(StyleSheet)
        
        # Get the address of the repository address
        PackageXML = os.path.join(os.path.dirname(__file__), "package.xml")
        self.ReproAdress = StandardFunctions.ReturnXML_Value(
            PackageXML, "url", "type", "repository"
        )
        
        # # load the RibbonStructure.json
        # self.ReadJson()
        
        # Check if there is a datafile. if not, ask the user to create one.
        DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
        if os.path.exists(DataFile) is False:
            Question = translate(
                "FreeCAD Ribbon",
                "The first time, a data file must be generated!\n"
                + "This can take a while! Do you want to proceed?",
            )
            Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
            if Answer == "yes":
                CacheFunctions.CreateCache(RestartFreeCAD=True)
            else:
                return
        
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
            if FileVersion != CacheFunctions.DataFileVersion:
                DataUpdateNeeded = True
        except Exception:
            DataUpdateNeeded = True
        if DataUpdateNeeded is True:        
            Question = translate(
                "FreeCAD Ribbon",
                "The current data file is based on an older format!\n"
                + "It is important to update the data!\n"
                + "Do you want to proceed?\n"
                + "This can take a while!",
            )

            Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
            if Answer == "yes":
                CacheFunctions.CreateCache(RestartFreeCAD=True)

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
                    + "Do you want to update the data?\n"
                    + "This can take a while!",
                )

                Answer = StandardFunctions.Mbox(
                    Question, "FreeCAD Ribbon", 1, "Question"
                )
                if Answer == "yes":
                    CacheFunctions.CreateCache(resetTexts=True, RestartFreeCAD=True)
        except Exception:
            pass

        # Load the standard lists for Workbenches, toolbars and commands
        self.List_Workbenches = Data["List_Workbenches"]
        self.StringList_Toolbars = Data["StringList_Toolbars"]
        self.List_Commands = Data["List_Commands"]

        # test if List_Commands is correct
        i = 5
        if len(self.List_Commands) > 0:
            for item in self.List_Commands:
                if len(item) < 5:
                    i = len(item)
                    break
        if i < 5:
            Question = translate(
                "FreeCAD Ribbon",
                "It seems that the data file is not up-to-date.\n"
                + "Do you want to update the data?\n"
                + "This can take a while!",
            )
            Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
            if Answer == "yes":
                CacheFunctions.CreateCache(RestartFreeCAD=True)

        # Load icons for all workbenches
        try:
            for IconItem in Data["WorkBench_Icons"]:
                isInList = False
                for item in self.List_WorkBenchIcons:
                    if item[0] == IconItem[0] and item[1] is not None and not item[1].isNull():
                        isInList = True
                if isInList is False:
                    Icon: QIcon = Serialize_Ribbon.deserializeIcon(IconItem[1])
                    item = [IconItem[0], Icon]
                    if item not in self.List_WorkBenchIcons:
                        self.List_WorkBenchIcons.append(item)
        except Exception as e:
            StandardFunctions.Print(f"{e.with_traceback(e.__traceback__)}", "Warning")
            pass
        
        # Load icons for all commands
        try:
            for CommandItem in self.List_Commands:
                isInList = False
                for IconItem in self.List_CommandIcons:
                    if CommandItem[0] == IconItem[0]:
                        isInList = True
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI: {CommandItem[0]} already present in the list", "Log")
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
                                    StandardFunctions.Print(f"Ribbon UI: {fileName} created from resources", "Log")
                    
                    if Icon is None or (Icon is not None and Icon.isNull()):
                        IconName = StandardFunctions.CommandInfoCorrections(CommandItem[0])["pixmap"]      
                        Icon = StandardFunctions.returnQiCons_Commands(CommandItem[0], IconName)
                        # Print a message when debug mode is enabled
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI: Icon for {CommandItem[0]} retrieved from FreeCAD", "Log")
                                    
                    # If the Icon is still none or empty, get it from the datafile
                    if Icon is None or (Icon is not None and Icon.isNull()):
                        for IconItem in Data["Command_Icons"]:
                            if IconItem[0] == CommandItem[0] and IconItem[0] != "" and CommandItem[0] != "":
                                Icon: QIcon = Serialize_Ribbon.deserializeIcon(IconItem[1])
                                # Print a message when debug mode is enabled
                                if Parameters.DEBUG_MODE:
                                    StandardFunctions.Print(f"Ribbon UI: Icon for {CommandItem[0]} retrieved from data file", "Log")
                    
                    # Add the icon to the icon list
                    item = [CommandItem[0], Icon]
                    self.List_CommandIcons.append(item)
        except Exception as e:
            StandardFunctions.Print(f"{e.with_traceback(e.__traceback__)}", "Warning")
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
                + "{}\n\n"
                + "Do you want to update the data?\n"
                + "This can take a while!",
            ).format(ListWB)
            Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
            if Answer == "yes":
                CacheFunctions.CreateCache(RestartFreeCAD=True)

        # Add dropdownbuttons to the list of commands
        try:
            for DropDownCommand, Commands in self.Dict_RibbonCommandPanel["dropdownButtons"].items():
                if isinstance(Commands, list):
                    CommandName = Commands[0][0]
                    IconName = ""
                    for CommandItem in self.List_Commands:
                        if CommandItem[0] == CommandName:
                            IconName = StandardFunctions.CommandInfoCorrections(CommandItem[1])["pixmap"]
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
                    StandardFunctions.Print(
                        "dropdownbuttons have wrong format. Please create them again!",
                        "Warning",
                    )
        except Exception as e:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(
                    f"{e.with_traceback(e.__traceback__)}", "Warning"
                )
            pass

        # endregion

        # Add the workbenches
        self.addWorkbenches()
        
        # Load the commands
        self.LoadCommands()
        
        # Add all toolbar to the listboxes for the panels
        self.LoadPanels()
        
        # Load all the macro lists
        self.LoadMacroButtons()
        self.LoadMacroLists()
        self.LoadMacroIcons()
        
        # Hide and disable the following controls:
        self.form.GlobalPanel.setHidden(True)
        self.form.GlobalPanel.setDisabled(True)
        
        # Connect the filter for the quick commands on the quickcommands tab
        def FilterWorkbench_NP():
            self.on_ListCategory_NP_TextChanged()

        #
        # --- AddCOmmandsTab ------------------
        #
        # Connect the filter for the quick commands on the quickcommands tab
        self.form.ListCategory_NP.currentTextChanged.connect(FilterWorkbench_NP)
        # Connect the searchbar for the quick commands on the quick commands tab
        self.form.SearchBar_NP.textChanged.connect(
            self.on_SearchBar_NP_TextChanged
        )
        
        # Connect the "CreateNewPanel" button
        self.form.CreateNewPanel.clicked.connect(self.on_CreateNewPanel_clicked)        
        
        #
        # --- CombinePanelsTab ------------------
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
        self.form.RemovePanel_CP.setToolTip(translate("FreeCAD Ribbon", "Remove panel"))
        self.form.RemovePanel_CP.connect(
            self.form.RemovePanel_CP,
            SIGNAL("clicked()"),
            self.on_RemovePanel_CP_clicked,
        )
        
        self.form.WorkbenchList_CP.setHidden(True)
        self.form.label_7.setHidden(True)
        
        #
        # --- CreateDropDownButtonTab ----------------
        #
        # Connect the Create dropdown button
        self.form.CreateControl_DDB.connect(
            self.form.CreateControl_DDB,
            SIGNAL("clicked()"),
            self.on_CreateControl_DDB_clicked,
        )

        # Connect dropdownselector on the create dropdown button Tab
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
        # --- MacroButtons ----------------
        #
        self.form.AddButton.clicked.connect(self.addMacroButton)
        self.form.MacroList.itemClicked.connect(self.MacroListItem_clicked)
        self.form.BrowseIcons.clicked.connect(self.BrowseMacroIcon)
        self.form.RemoveButton.clicked.connect(self.removeMacroButton)
        self.form.SelectMacro.currentTextChanged.connect(self.selectMacro)
                
        # --- Form controls ------------------
        #
        # Connect the reload button
        self.form.LoadWB.clicked.connect(lambda: self.on_ReloadWB_clicked(RestartFreeCAD=True))
        # Set the icon and size for the refresh button
        self.form.LoadWB.heightForWidth(1)
        self.form.LoadWB.setIcon(Gui.getIcon("view-refresh"))
        self.form.LoadWB.setIconSize(QSize(20, 20))
        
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
        
        # Connect the OK and Cancel buttons
        if Parameters.DOCKED_DIALOGS is True:
            self.form.cancelButton_2.clicked.connect(self.on_Cancel_Clicked)
            self.form.okButton_2.clicked.connect(self.on_Ok_Clicked)
            self.form.applyButton_2.clicked.connect(self.on_Apply_Clicked)
        else:
            self.form.cancelButton.clicked.connect(self.on_Cancel_Clicked)
            self.form.okButton.clicked.connect(self.on_Ok_Clicked)
            self.form.applyButton.clicked.connect(self.on_Apply_Clicked)
            
        # Connect the helpbutton
        self.form.HelpButton.setIcon(Gui.getIcon("help-browser"))
        self.form.HelpButton.clicked.connect(self.on_Helpbutton_clicked)
        
        # Set the correct workbench active and connect it with the tab change
        RibbonBar.TabChanged.connect(self.setWB)
        self.setWB()
        
        # Hide the correct ok and cancel button when the form is docked or not
        if Parameters.DOCKED_DIALOGS is True:
            self.form.okButton.setHidden(True)
            self.form.cancelButton.setHidden(True)
            self.form.applyButton.setHidden(True)
        else:
            self.form.DockedButtonFrame.setHidden(True)

        # Set the first tab active
        self.form.tabWidget.setCurrentIndex(0)
        
        # Enable drag for the listWidget.
        #
        # Qt6
        try:
            self.form.ListCategory_NP.setSupportedDragActions(Qt.DropAction.CopyAction|Qt.DropAction.MoveAction)
            self.form.MacroList.setSupportedDragActions(Qt.DropAction.CopyAction|Qt.DropAction.MoveAction)
        except Exception:
            pass
        # Qt5
        try:
            from PySide2 import QtWidgets
            self.form.ListCategory_NP.setDragDropMode(QtWidgets.QAbstractItemView.DragDrop)
            self.form.ListCategory_NP.setAcceptDrops(True)            
            self.form.ListCategory_NP.setDragEnabled(True)
            
            self.form.MacroList.setDragDropMode(QtWidgets.QAbstractItemView.DragDrop)
            self.form.MacroList.setAcceptDrops(True)
            self.form.MacroList.setDragEnabled(True)
        except Exception:
            pass    
       
        # self.form.SetShortcut.keyPressEvent = lambda event: self.KeyPressEvent_Macro(event)
        self.form.SetShortcut.installEventFilter(EventFilter_Macro(self.form))

        self.isLoaded = True
        
        while QApplication.overrideCursor() is not None:
            QApplication.restoreOverrideCursor()
        return        
    
    def KeyPressEvent_Macro(event: QKeyEvent):
        if event.matches(QKeySequence.StandardKey.Copy) or event.matches(QKeySequence.StandardKey.Paste) or event.matches(QKeySequence.StandardKey.Cut):
            event.ignore()
        else:
            return event
        
    def addWorkbenches(self):
        ShadowList = []  # List to add the commands and prevent duplicates

        # Fill the Workbenches available, selected and workbench list
        self.form.ListCategory_NP.clear()
        self.form.ListCategory_DDB.clear()

        # Add "All" to the categoryListWidgets
        All_KeyWord = translate("FreeCAD Ribbon", "All")
        self.form.ListCategory_NP.addItem(All_KeyWord, "All", [All_KeyWord, "All", "All"])
        self.form.ListCategory_DDB.addItem(All_KeyWord, "All", [All_KeyWord, "All", "All"])
        
        # Add "Standard" to the list for the panels
        Standard_KeyWord = translate("FreeCAD Ribbon", "Standard")
        self.form.ListCategory_NP.addItem(Gui.getIcon("freecad"), Standard_KeyWord, [Standard_KeyWord, "Standard", "Standard"])
        self.form.ListCategory_DDB.addItem(Gui.getIcon("freecad"), Standard_KeyWord, [Standard_KeyWord, "Standard", "Standard"])
        
        # Add "Macro" to the list for the panels
        Standard_KeyWord = translate("FreeCAD Ribbon", "Macro buttons")
        self.form.ListCategory_NP.addItem(Gui.getIcon("media-record"), Standard_KeyWord, [Standard_KeyWord, "Macro", "Macro"])
        self.form.ListCategory_DDB.addItem(Gui.getIcon("media-record"), Standard_KeyWord, [Standard_KeyWord, "Macro", "Macro"])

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
            
            if WorkbenchTitle in self.List_IgnoredWorkbenches:
                continue
            if WorkbenchName in self.List_IgnoredWorkbenches:
                continue

            if [WorkbenchName, WorkbenchTitle] not in ShadowList:
                 # Get the translate worbench title
                if len(workbench) == 5:
                    WorkbenchTitle = workbench[4]
                else:
                    WorkbenchTitle = workbench[2]

                # Define a new ListWidgetItem.
                Icon: QIcon = self.ReturnWorkbenchIcon(WorkbenchName)  

                # Add the ListWidgetItem also to the categoryListWidgets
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

        self.form.ListCategory_NP.setCurrentText(All_KeyWord)
        self.form.ListCategory_DDB.setCurrentText(All_KeyWord)

        return    
       
    def LoadCommands(self):
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
        
        """Fill the Quick Commands Available and Selected"""
        self.form.CommandsAvailable_NP.clear()
        self.form.CommandList_DDB.clear()
        self.form.CommandsAvailable_DDB.clear()
        self.form.NewControl_DDB.clear()
        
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
        
        ShadowList = []  # List to add the commands and prevent duplicates
        for CommandItem in self.List_Commands:
            CommandName = CommandItem[0]
            if CommandName == None:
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
            
            # If the command is from an ignored workbench, skip it
            WorkBenchName = CommandItem[3]            
            WorkbenchTitle = ""
            
            Icon = QIcon()
            Icon = self.ReturnCommandIcon(CommandName=CommandName)
            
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
            
            # Get the data from the parameters if it is a macro button
            pixMap = ""
            if CommandName.startswith("Std_Macro"):
                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
                if CommandName in preferences.GetGroups():
                    preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{CommandName}")
                    
                    # Get the command info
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
                        ListWidgetItem.setToolTip(
                            CommandName
                        )  # Use the tooltip to store the actual command.

                        # Add the ListWidgetItem to the correct ListWidget
                        self.form.CommandsAvailable_NP.addItem(ListWidgetItem)
                        # Append a clone of the item to the listwidget item list
                        self.listWidgetItems_NP.append(ListWidgetItem.clone())
                        
                        command = Gui.Command.get(CommandName)
                        if (command is not None and len(command.getAction()) == 1) or CommandName.startswith("Std_Macro"):
                            # Add clones of the listWidgetItem to the other listwidgets
                            self.form.CommandsAvailable_DDB.addItem(ListWidgetItem.clone())
                            # Append a clone of the item to the listwidget item list
                            self.listWidgetItems_DDB.append(ListWidgetItem.clone())

                    # If there are any dropdown buttons in the json file, add them to the dropdown list
                    if (str(CommandName).endswith("_ddb") and "dropdownButtons" in self.Dict_RibbonCommandPanel):
                        self.form.CommandList_DDB.addItem(CommandName.replace("_ddb", ""))

                    ShadowList.append(CommandName)

        # Add a "new" item to the dropdown list
        self.form.CommandList_DDB.addItem(translate("FreeCAD Ribbon", "New"), "new")
        self.form.CommandList_DDB.setCurrentText(translate("FreeCAD Ribbon", "New"))
        return

    # region - Add commands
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
            self.form.ListCategory_NP,
        )
        return

    def on_CreateNewPanel_clicked(self):
        if self.form.PanelTitle.text() != "":
            IsGlobal = False
            Question = translate(
                "FreeCAD Ribbon", 
                "Do you want add this panel to all tabs?",
            )
            Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
            if Answer == "yes":
                IsGlobal = True
                 
            RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
            RibbonBar.CreateNewPanel(self.form.PanelTitle.text(), IsGlobal)
        return
    # endregion---------------------------------------------------------------------------------------
    
    # region - Combine panels tab
    def setWB(self):
        # Get the ribbon, the current wb title and name
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        self.CurrentWorkBenchTitle = RibbonBar.currentCategory().title()
        self.CurrentWorkBenchName = RibbonBar.currentCategory().objectName()
        # Activate the correct workbench in this dialog (ComboBox is hidden)
        self.on_WorkbenchList_CP__activated()
        
        return
    
    def on_WorkbenchList_CP__activated(self, setCustomToolbarSelector_CP: bool = False):
        try:
            RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
            
            # Set the workbench name.
            WorkBenchName = self.CurrentWorkBenchName
            WorkBenchTitle = self.CurrentWorkBenchTitle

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
            if "customToolbars" in self.Dict_RibbonCommandPanel:
                CustomPanel = self.List_ReturnCustomPanel(
                    self.Dict_RibbonCommandPanel, WorkBenchName=WorkBenchName
                )
                for CustomToolbar in CustomPanel:
                    if CustomToolbar[1] == WorkBenchTitle or CustomToolbar[1] == "Global":
                        wbToolbars.append(CustomToolbar[0])
            # Get the new panels per workbench
            if "newPanels" in self.Dict_RibbonCommandPanel:
                NewPanels = self.List_ReturnNewPanel(
                    self.Dict_RibbonCommandPanel, WorkBenchName=WorkBenchName, PanelDict="newPanels"
                )
                for Newpanel in NewPanels:
                    if Newpanel[1] == WorkBenchTitle:
                        wbToolbars.append(Newpanel[0])
                # Get the new panels globally
                NewPanels = self.List_ReturnNewPanel(
                    self.Dict_RibbonCommandPanel, WorkBenchName="Global", PanelDict="newPanels"
                )
                for Newpanel in NewPanels:
                    if Newpanel[1] == "Global":
                        wbToolbars.append(Newpanel[0])                          

            # Clear the listwidget before filling it
            self.form.PanelAvailable_CP.clear()
            # Sort the toolbar list
            wbToolbars = self.SortedPanelList(wbToolbars, WorkBenchName)

            # Go through the toolbars and check if they must be ignored.
            shadowList = []
            for Toolbar in wbToolbars:
                if Toolbar in shadowList:
                    continue
                IsIgnored = False
                if "ignoredToolbars" in self.Dict_RibbonCommandPanel:
                    for IgnoredToolbar in self.Dict_RibbonCommandPanel["ignoredToolbars"]:
                        if Toolbar.lower() == IgnoredToolbar.lower():
                            IsIgnored = True

                    # If the are not to be ignored, add them to the listwidget
                    if IsIgnored is False and Toolbar != "":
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
                        
                        # Add the toolbar to the shadow list to prevent from being added more than once.
                        shadowList.append(Toolbar)

                        if setCustomToolbarSelector_CP is True:
                            self.form.CustomToolbarSelector_CP.setCurrentText(
                                translate("FreeCAD Ribbon", "New")
                            )
                            self.form.CustomToolbarSelector_CP.setItemData(
                                0, "new", Qt.ItemDataRole.UserRole
                            )

                        # Activate all buttons
                        RibbonBar.activateButtons()

                self.form.PanelSelected_CP.clear()       
        except Exception as e:
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI:\n{e}", "Warning")
            pass
        return

    def on_MoveUpPanelCommand_CP_clicked(self):
        self.MoveItem(ListWidget=self.form.PanelSelected_CP, Up=True)

        # # Enable the apply button
        # if self.CheckChanges() is True:
        #     self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveDownPanelCommand_CP_clicked(self):
        self.MoveItem(ListWidget=self.form.PanelSelected_CP, Up=False)

        # # Enable the apply button
        # if self.CheckChanges() is True:
        #     self.form.UpdateJson.setEnabled(True)

        return

    def on_AddPanel_CP_clicked(self):
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
        
        SelectedToolbars = self.form.PanelAvailable_CP.selectedItems()

        # Set the workbench name.
        WorkbenchName = self.CurrentWorkBenchName

        # Get the dict with the toolbars of this workbench
        ToolbarItems = self.returnToolbarCommands(WorkbenchName)
        # Get the custom toolbars from each installed workbench
        CustomCommands = self.Dict_ReturnCustomToolbars(WorkbenchName)
        ToolbarItems.update(CustomCommands)
        # Get the global custom toolbars
        CustomCommands = self.Dict_ReturnCustomToolbars_Global()
        ToolbarItems.update(CustomCommands)
        # Get the new panels from each installed workbench
        NewPanelCommands = self.Dict_ReturnNewPanel(self.Dict_RibbonCommandPanel, WorkbenchName)
        ToolbarItems.update(NewPanelCommands)
        # Get the global new panels
        NewPanelCommands = self.Dict_ReturnNewPanel(self.Dict_RibbonCommandPanel)
        ToolbarItems.update(NewPanelCommands)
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
                        Icon = self.ReturnCommandIcon(CommandName=CommandName)
                        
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

        # # Enable the apply button
        # if self.CheckChanges() is True:
        #     self.form.UpdateJson.setEnabled(True)

        return

    def on_AddCustomPanel_CP_clicked(self):      
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
          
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

        WorkBenchName = self.CurrentWorkBenchName
        WorkBenchTitle = self.CurrentWorkBenchTitle
        # Create item that defines the custom toolbar
        MenuName = ""
        Commands = []
        PixMap = ""
        for i in range(self.form.PanelSelected_CP.count()):
            ListWidgetItem = self.form.PanelSelected_CP.item(i)
            # MenuName = ListWidgetItem.text()
            CommandName = ListWidgetItem.data(Qt.ItemDataRole.UserRole)[1]
            # if the translated menuname from the ListWidgetItem is equel to the MenuName from the command
            # Add the commandName to the list commandslist for this custom panel
            for CommandItem in self.List_Commands:
                if CommandItem[0] == CommandName and CommandName.startswith("Std_Macro") is False:
                    MenuName = CommandItem[2].replace("&", "")
                    # For FC 1.1.0, use commandnames instead of menu names
                    if StandardFunctions.checkFreeCADVersion(
                            Parameters.FreeCAD_Version["mainVersion"],
                            Parameters.FreeCAD_Version["subVersion"],
                            Parameters.FreeCAD_Version["patchVersion"],
                            Parameters.FreeCAD_Version["gitVersion"],
                        ) is True:
                        MenuName = CommandItem[0]
            
            # Get info for macro buttons
            if CommandName.startswith("Std_Macro"):
                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
                if CommandName in preferences.GetGroups():
                    preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{CommandName}")
                    
                    PixMap = preferences.GetString("Pixmap")
                    Icon = self.ReturnCommandIcon(PixMap)
                    if Icon is None or (Icon is not None and Icon.isNull()):                                                
                        Icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))
                    
                    MenuName = CommandName
            Commands.append(MenuName)

            # Get the original toolbar
            OriginalToolbar = ListWidgetItem.data(Qt.ItemDataRole.UserRole)[0]

            # Create or modify the dict that will be entered
            StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["customToolbars", WorkBenchName, CustomPanelTitle + Suffix, "commands", MenuName])
            # Update the custom toolbar dict
            self.Dict_RibbonCommandPanel["customToolbars"][WorkBenchName][CustomPanelTitle + Suffix]["commands"][MenuName] = OriginalToolbar                    

        # Check if the custom panel is selected in the Json file
        IsInList = False
        for j in range(self.form.CustomToolbarSelector_CP.count()):
            CustomToolbar = self.form.CustomToolbarSelector_CP.itemText(j)
            if CustomToolbar == f"{CustomPanelTitle}, {WorkBenchTitle}":
                IsInList = True

        # If the custom panel is not in the json file, add it to the QComboBox
        if IsInList is False:
            self.form.CustomToolbarSelector_CP.addItem(f"{CustomPanelTitle}, {WorkBenchTitle}")

            # Set the Custom panel as current text for the QComboBox
            self.form.CustomToolbarSelector_CP.setCurrentText(f"{CustomPanelTitle}, {WorkBenchTitle}")

        # Add the order of panels to the Json file
        StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchName, "toolbars", "order"])
        ToolbarOrder: list = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"]
        if (CustomPanelTitle + Suffix) not in ToolbarOrder:
            ToolbarOrder.append(CustomPanelTitle + Suffix)
        self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"] = ToolbarOrder
        
        for Command in Commands:
            StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchName, "toolbars", CustomPanelTitle + Suffix, "commands", Command, "size"], endEmpty=True)            
            StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchName, "toolbars", CustomPanelTitle + Suffix, "commands", Command, "text"], endEmpty=True)
            StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchName, "toolbars", CustomPanelTitle + Suffix, "commands", Command, "icon"], endEmpty=True)
            self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][CustomPanelTitle + Suffix]["commands"][Command]["size"] = "small"
            self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][CustomPanelTitle + Suffix]["commands"][Command]["text"] = MenuName
            self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][CustomPanelTitle + Suffix]["commands"][Command]["icon"] = PixMap
        StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchName, "toolbars", CustomPanelTitle + Suffix, "order"], endEmpty=True)
        self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][CustomPanelTitle + Suffix]["order"] = Commands

        AddPanel = True

        # Create the new panel in the ribbon
        newPanel = RibbonBar.CreatePanel(
            workbenchName=WorkBenchName,
            panelName=CustomPanelTitle + Suffix,
            addPanel=AddPanel,
            Dict=self.Dict_RibbonCommandPanel,
            UpdateDict=True,
            ignoreColumnLimit=True,
            showEnableControl=True,
            ActivateButtons=True
            )
        
        # Add the newPanel to the list of CombinePanels
        RibbonBar.longPanels.append(newPanel)
        
        # Remove the original panels
        panelsToRemove = []
        for key, value in self.Dict_RibbonCommandPanel["customToolbars"][WorkBenchName][CustomPanelTitle + Suffix]["commands"].items():
            for title, objPanel in RibbonBar.currentCategory().panels().items():
                if objPanel.objectName() == value:
                    # hide the enable checkboxes and hide the panel if it is unchecked
                    titleLayout = objPanel._titleLayout
                    EnableControl = titleLayout.itemAt(0).widget()
                    if EnableControl is not None:
                        EnableControl.setCheckState(Qt.CheckState.Unchecked) 
                        panelsToRemove.append(objPanel)
                        # Hide the panel
                        objPanel.hide()
                        # Write the state to the structure
                        StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel, ["workbenches", WorkBenchName, "toolbars", objPanel.objectName(), "Enabled"])
                        self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"][objPanel.objectName()]["Enabled"] = False
                                
        # Remove the panels also from the current category. Othewise the will showup on clicking Ok
        for panel in panelsToRemove:
            # RibbonBar.currentCategory().removeWidget(panel)
            panel.hide()
        return

    def on_CustomToolbarSelector_CP_activated(self):
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
        
        self.form.PanelSelected_CP.clear()

        # If the selected item is "new", clear the list widgets and exit
        if self.form.CustomToolbarSelector_CP.currentData(Qt.ItemDataRole.UserRole) == "new":
            self.form.PanelAvailable_CP.clear()
            self.form.PanelName_CP.clear()
            self.on_WorkbenchList_CP__activated()
            return

        # Get the current custom toolbar name
        CustomPanelTitle = ""
        WorkBenchTitle = ""
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        if self.form.CustomToolbarSelector_CP.currentText() != "":
            CustomPanelTitle = (
                self.form.CustomToolbarSelector_CP.currentText().split(", ")[0]
                + "_custom"
            )
            WorkBenchTitle = self.form.CustomToolbarSelector_CP.currentText().split(", ")[1]
            category = RibbonBar.categories()[WorkBenchTitle]
            if category is not None:
                RibbonBar.setCurrentCategory(category)
                self.setWB()
            
            ShadowList = (
                []
            )  # Create a shadow list. To check if items are already existing.
            WorkBenchName = ""
            for WorkBench in self.Dict_RibbonCommandPanel["customToolbars"]:
                for CustomToolbar in self.Dict_RibbonCommandPanel["customToolbars"][WorkBench]:
                    if CustomToolbar == CustomPanelTitle:
                        WorkBenchName = WorkBench

                        # Get the commands and their original toolbar
                        for key, value in list(self.Dict_RibbonCommandPanel["customToolbars"][WorkBenchName][CustomPanelTitle]["commands"].items()):
                            for CommandItem in self.List_Commands:
                                # Check if the items is already there
                                # if not, continue
                                if not CommandItem[0] in ShadowList:
                                    CommandName = CommandItem[0]
                                    if CommandName == key and CommandItem[3] == WorkBenchName:
                                        MenuName = CommandItem[4].replace("&", "").replace("_custom", "")

                                        # Define a new ListWidgetItem.
                                        ListWidgetItem = QListWidgetItem()
                                        ListWidgetItem.setText(MenuName)
                                        ListWidgetItem.setData(Qt.ItemDataRole.UserRole, [value, CommandName])
                                        Icon = QIcon()
                                        Icon = self.ReturnCommandIcon(CommandName=CommandName)
                                        if Icon is not None:
                                            ListWidgetItem.setIcon(Icon)

                                        if ListWidgetItem.text() != "":
                                            self.form.PanelSelected_CP.addItem(ListWidgetItem)

                                        # Add the command to the shadow list
                                        ShadowList.append(CommandItem[0])

            self.form.PanelName_CP.setText(CustomPanelTitle.split("_")[0])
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
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        for WorkBench in self.List_Workbenches:
            if WorkBench[2] == WorkBenchTitle:
                WorkBenchName = WorkBench[0]
                try:
                    for panel, commands in list(self.Dict_RibbonCommandPanel["customToolbars"][WorkBenchName].items()):
                        if panel == CustomPanelTitle:
                            # Get the order list
                            orderList: list = self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"]
                            
                            ListPanels = []
                            for command, toolbar in self.Dict_RibbonCommandPanel["customToolbars"][WorkBenchName][panel]["commands"].items():
                                if toolbar not in ListPanels:
                                    ListPanels.append(toolbar)

                            # Add the original panels
                            for toolbar in ListPanels:
                                TB = mw.findChildren(QToolBar, toolbar)
                                if TB is not None:
                                    # Create the panel based on the toolbars
                                    newPanel = RibbonBar.CreatePanel(workbenchName=WorkBenchName, panelName=toolbar, addPanel=False, Dict=self.Dict_RibbonCommandPanel, showEnableControl=True, ActivateButtons=True, CheckCustomPanels=False)                                                                        
                                    if newPanel is not None:
                                    # show the enable checkboxes  
                                        titleLayout: QHBoxLayout = newPanel._titleLayout
                                        EnableControl = titleLayout.itemAt(0).widget()
                                        if EnableControl is not None:
                                            EnableControl.setVisible(True)
                                            EnableControl.setChecked(True)
                                        # Add the original panel to the orderList
                                        if toolbar not in orderList:
                                            orderList.append(toolbar)
                                        # Add the panel
                                        index = orderList.index(toolbar)
                                        RibbonBar.currentCategory().insertWidget(newPanel, index)
                                        # Update the dict of the currentCategory with the new panel
                                        RibbonBar.currentCategory()._panels[newPanel.objectName()] = newPanel   
                                        RibbonBar.OriginalPanelsToRemove.append
                                    else:
                                        StandardFunctions.Print(f"Ribbon UI: Creating a panel from toolbar {toolbar} resulted in an 'None' result")
                            
                            # Remove the custom panel
                            #
                            # Close the panel first before removing
                            panelToRemove = RibbonBar.currentCategory().panels()[panel]
                            RibbonBar.CustomPanelsToRestore.append(panelToRemove)                       
                            panelToRemove.close()
                                                                          
                            # remove the custom toolbar from the combobox
                            for i in range(self.form.CustomToolbarSelector_CP.count()):
                                if (self.form.CustomToolbarSelector_CP.itemText(i).split(", ")[0] == panel):
                                    if (self.form.CustomToolbarSelector_CP.itemText(i).split(", ")[1] == WorkBenchTitle and self.form.CustomToolbarSelector_CP.itemText(i).split(", ")[1] != ""):
                                        self.form.CustomToolbarSelector_CP.removeItem(i)
                                        self.form.CustomToolbarSelector_CP.setCurrentText(self.form.CustomToolbarSelector_CP.itemText(i - 1))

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
                        raise (e)
                    raise (e)
        return
    # endregion---------------------------------------------------------------------------------------
    
    # region - Create dropdown buttons tab
    def on_CreateControl_DDB_clicked(self):
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
        
        DropDownButton = []
        DropDownName = ""
        Suffix = ""
        if self.form.ControlName_DDB.text() != "":
            DropDownName = self.form.ControlName_DDB.text()
        if self.form.ControlName_DDB.text() == "":
            StandardFunctions.Mbox(
                translate(
                    "FreeCAD Ribbon", "Enter a name for your dropdown button first!"
                ),
                "",
                0,
                "Warning",
            )
            return
        IsInlist = False
        # If the dropdownbutton is already created, just return
        for Button in self.newDDBList:
            if DropDownName == Button:
                return

        # Add all commands for the new dropdown button in a list
        for i in range(self.form.NewControl_DDB.count()):
            ListWidgetItem = self.form.NewControl_DDB.item(i)

            for CommandItem in self.List_Commands:
                if CommandItem[0] == ListWidgetItem.data(Qt.ItemDataRole.UserRole):
                    CommandName = CommandItem[0]
                    WorkBenchName = CommandItem[3]
                    IsInlist = False
                    for item in DropDownButton:
                        if item[0] == CommandName:
                            IsInlist = True
                    if IsInlist is False:
                        DropDownButton.append([CommandName, WorkBenchName])

            # Create or modify the dict that will be entered
            Suffix = "_ddb"
            StandardFunctions.add_keys_nested_dict(self.Dict_RibbonCommandPanel["dropdownButtons"], [DropDownName + Suffix], endEmpty=True)

        # Update the dict
        self.Dict_RibbonCommandPanel["dropdownButtons"][DropDownName + Suffix] = DropDownButton

        # Add the dropdown button to the command list widgets
        FirstCommand = DropDownButton[0][0]
        Icon = QIcon()
        IconName = StandardFunctions.CommandInfoCorrections(FirstCommand)["pixmap"]
        Icon = self.ReturnCommandIcon(CommandName=FirstCommand)
                            
        ListWidgetItem = QListWidgetItem()
        ListWidgetItem.setText(DropDownName)
        ListWidgetItem.setData(Qt.ItemDataRole.UserRole, DropDownName + Suffix)
        if Icon is not None:
            ListWidgetItem.setIcon(Icon)
            # Add the ListWidgetItem to the several listWidgets
            self.form.CommandsAvailable_NP.addItem(ListWidgetItem)
            # self.form.CommandsAvailable_DDB.addItem(ListWidgetItem.clone())

            # Add the command to the list of commands
            self.List_Commands.append([DropDownName + Suffix, IconName, DropDownName, "General", DropDownName])

            # Add the drop down buttoon to the combobox
            self.form.CommandList_DDB.addItem(DropDownName)
            # make sure that no command is selected by default
            # to prevent accidental removal
            self.form.CommandList_DDB.setCurrentText("")
            # Add the command to the temporary list
            self.newDDBList.append(DropDownName)

        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        self.Dict_RibbonCommandPanel["dropdownButtons"].update(self.Dict_RibbonCommandPanel["dropdownButtons"])
        return

    def on_CommandList_DDB_activated(self):
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 

        self.form.NewControl_DDB.clear()
        DropDownControl = self.form.CommandList_DDB.currentText() + "_ddb"

        if self.form.CommandList_DDB.currentData(Qt.ItemDataRole.UserRole) == "new":
            self.form.NewControl_DDB.clear()
            return

        # if the dropdown text is not empty, continue
        if DropDownControl != "" and "dropdownButtons" in self.Dict_RibbonCommandPanel:
            # Go through the dropdown buttons.
            for DropDownButton, Commands in list(
                self.Dict_RibbonCommandPanel["dropdownButtons"].items()
            ):
                # If the DropDownButton is equal to the text in the combobox, go through its commands
                if DropDownButton == DropDownControl:
                    for CommandName in Commands:
                        # for i in range(self.form.CommandsAvailable_DDB.count()):
                        for i in range(len(self.listWidgetItems_DDB)):
                            ListWidgetItem = self.listWidgetItems_DDB[i].clone()
                            if ListWidgetItem.data(Qt.ItemDataRole.UserRole).startswith("Std_Macro"):
                                print(ListWidgetItem.data(Qt.ItemDataRole.UserRole))

                            # If the command is equal to one in the commandsavaialble listwidget,
                            # Move it to the listwidget for the dropdown button.
                            if (
                                ListWidgetItem.data(Qt.ItemDataRole.UserRole)
                                == CommandName[0]
                            ):
                                IsInList = False
                                for i in range(self.form.NewControl_DDB.count()):
                                    if self.form.NewControl_DDB.item(i).data(Qt.ItemDataRole.UserRole) == CommandName[0]:
                                        IsInList = True
                                        break
                                
                                if IsInList is False:
                                    self.form.NewControl_DDB.addItem(ListWidgetItem.clone())
                                    self.form.CommandsAvailable_DDB.removeItemWidget(
                                        ListWidgetItem
                                    )
                                    # load the text as well
                                    self.form.ControlName_DDB.setText(
                                        DropDownControl.split("_")[0]
                                    )

        return

    def on_RemoveControl_DDB_clicked(self):
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
        
        DropDownControl = self.form.CommandList_DDB.currentText() + "_ddb"

        if DropDownControl != "" and "dropdownButtons" in self.Dict_RibbonCommandPanel:
            for DropDownButton, Commands in list(
                self.Dict_RibbonCommandPanel["dropdownButtons"].items()
            ):
                if DropDownButton == DropDownControl:
                    # remove the custom toolbar also from the workbenches dict
                    del self.Dict_RibbonCommandPanel["dropdownButtons"][DropDownButton]

                    # remove the command from the quickaccess toolbar
                    newList = []
                    for item in self.Dict_RibbonCommandPanel["quickAccessCommands"]:
                        if item != DropDownControl:
                            newList.append(item)
                    self.Dict_RibbonCommandPanel["quickAccessCommands"] = newList

                    # remove the control from the combobox
                    for i in range(self.form.CommandList_DDB.count()):
                        if (
                            self.form.CommandList_DDB.itemText(i) + "_ddb"
                            == DropDownControl
                        ):
                            self.form.CommandList_DDB.removeItem(i)

                    # Set the current text to new
                    self.form.CommandList_DDB.setCurrentText("New")

                    if self.form.CommandList_DDB.currentText() == "New":
                        self.form.NewControl_DDB.clear()
                        self.form.ControlName_DDB.clear()

            # # Enable the apply button
            # if self.CheckChanges() is True:
            #     self.form.UpdateJson.setEnabled(True)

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

        # # Enable the apply button
        # if self.CheckChanges() is True:
        #     self.form.UpdateJson.setEnabled(True)

        return

    def on_RemoveCommand_DDB_clicked(self):
        self.AddItem(
            SourceWidget=self.form.NewControl_DDB,
            DestinationWidget=self.form.CommandsAvailable_DDB,
            CheckIfInList=False,
        )

        # # Enable the apply button
        # if self.CheckChanges() is True:
        #     self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveUpCommand_DDB_clicked(self):
        self.MoveItem(ListWidget=self.form.NewControl_DDB, Up=True)

        # # Enable the apply button
        # if self.CheckChanges() is True:
        #     self.form.UpdateJson.setEnabled(True)

        return

    def on_MoveDownCommand_DDB_clicked(self):
        self.MoveItem(ListWidget=self.form.NewControl_DDB, Up=False)

        # # Enable the apply button
        # if self.CheckChanges() is True:
        #     self.form.UpdateJson.setEnabled(True)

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
            
            self.List_Commands.append(
                [
                    name,
                    pixMap,
                    menuText,
                    "Macro",
                    menuText,
                ]
            )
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
        NoColumns = round((len(self.List_CommandIcons) + len(MacroIcons)) / NoRows)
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
                        # icon = self.ReturnCommandIcon(item[0])     
                        icon = self.ReturnCommandIcon(item[0])
                        if icon is not None and not icon.isNull() and icon.pixmap(64,64).toImage().bytesPerLine() >= 256:
                            button = QToolButton()
                            button.setIcon(icon)
                            button.setToolTip(item[0])
                            button.setIconSize(QSize(TableWidget.columnWidth(i2), TableWidget.columnWidth(i2)))
                            button.setFixedSize(TableWidget.columnWidth(i2),TableWidget.rowHeight(i1))
                            button.clicked.connect(lambda e, y=item[0]: self.TableCellButton_Clicked(y))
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
                            button.clicked.connect(lambda e, y=item[0]: self.TableCellButton_Clicked(y))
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
    
    def TableCellButton_Clicked(self, commandName):
        icon = self.ReturnCommandIcon(commandName)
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
            
            # These must be selected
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
    
    def removeMacroButton(self):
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
            icon = QIcon()
            self.form.SelectIcon.setIcon(QIcon())        
            icon = self.ReturnCommandIcon(e.toolTip())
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
        
    # region - Form controls
    def on_Cancel_Clicked(self):
        # Close function is done in eventFilter
        #
        # Update the IconList
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        RibbonBar.List_CommandIcons = self.List_CommandIcons
        RibbonBar.List_WorkBenchIcons = self.List_WorkBenchIcons
        # Cloase the form
        self.form.close()
        return
        
    def on_Ok_Clicked(self):
        self.okClicked = True
        with QScopedCursorOverride():
            # Get the ribbon
            RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
            # Update the IconList
            RibbonBar.List_CommandIcons = self.List_CommandIcons
            RibbonBar.List_WorkBenchIcons = self.List_WorkBenchIcons
            RibbonBar.workBenchDict.update(self.Dict_RibbonCommandPanel)
            # RibbonBar.workBenchDict = self.Dict_RibbonCommandPanel
            # Go throug the customized categories and save any changes 
            RibbonBar.handleContextMenuAction("Start")
            # Clear the lists
            RibbonBar.CustomizedCategories.clear()
        return

    def on_Apply_Clicked(self):
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        # Update the IconList
        RibbonBar.List_CommandIcons = self.List_CommandIcons
        RibbonBar.List_WorkBenchIcons = self.List_WorkBenchIcons
        RibbonBar.workBenchDict.update(self.Dict_RibbonCommandPanel)      
        RibbonBar.on_ApplyClicked()
        return
    
    def on_Helpbutton_clicked(self):
        if self.ReproAdress != "" or self.ReproAdress is not None:
            if not self.ReproAdress.endswith("/"):
                self.ReproAdress = self.ReproAdress + "/"

            Adress = self.ReproAdress + "wiki"
            webbrowser.open(Adress, new=2, autoraise=True)
        return
        
    def on_ReloadWB_clicked(self, RestartFreeCAD=False):
        # minimize the dialog
        DockWidget = mw.findChild(QDockWidget, "RibbonLayout")
        if DockWidget is None:
            self.form.hide()
        
        # Create the data file
        CacheFunctions.CreateCache(RestartFreeCAD=RestartFreeCAD)

        # show the dialog
        if DockWidget is None:
            self.form.show()
        return
    # endregion
    
    # region - Helper functions
    def FilterCommands_SearchBar(
        self,
        ListWidget_Commands: QListWidget,
        SearchBar: QLineEdit,
        ListWidget_WorkBenches: QListWidget,
        SingleCommandsOnly = False,
    ):
        # Get the text in the searchbar as lower case. (This makes it not sensitive for Upper or lower cases)
        SearchbarText = SearchBar.text().lower()

        # Clear the listwidget
        ListWidget_Commands.clear()

        if (ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole) != "All") or SearchbarText != "":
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
                # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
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
                        # and MenuNameTranslated.lower().startswith(SearchbarText)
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
                                    WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText
                                else:
                                    WorkbenchTitle = WorkBenchName
                            except Exception:
                                if Parameters.DEBUG_MODE is True:
                                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", "Warning")
                                return
                            try:
                                if (
                                    ListWidget_WorkBenches is not None and
                                    WorkbenchTitle
                                    == ListWidget_WorkBenches.currentData(
                                        Qt.ItemDataRole.UserRole
                                    )[2]
                                    or ListWidget_WorkBenches.currentText() == translate("FreeCAD Ribbon", "All")
                                    or ListWidget_WorkBenches.currentText() == translate("FreeCAD Ribbon", "Macro")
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
                                            )

                                            if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                                ListWidget_Commands.addItem(ListWidgetItem.clone())
                                            # Add the commandName to the shadowList
                                            ShadowList.append(CommandName)
                                        
                                    if Icon.isNull() or Icon is None:
                                        if Parameters.DEBUG_MODE is True:
                                            StandardFunctions.Print(
                                                f"{CommandName} has no icon!", "Warning"
                                            )
                                        
                            except Exception as e:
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
            for item in self.listWidgetItems_NP:     
                try:                       
                    listWidgetItems_NP.append(item.clone())
                    CommandName = item.data(Qt.ItemDataRole.UserRole)
                    command = Gui.Command.get(CommandName)
                    if (command is not None and len(command.getAction()) == 1) or CommandName.startswith("Std_Macro"):
                        listWidgetItems_DDB.append(item.clone())
                except Exception:
                    pass
            # replace the stored listwidget items with the new list                      
            self.listWidgetItems_NP = listWidgetItems_NP
            self.listWidgetItems_DDB = listWidgetItems_DDB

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
                # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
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
                    if (SearchbarText != ""
                        and SearchbarText in MenuNameTranslated.lower()
                    ) or SearchbarText == "":
                        if ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole) != "All":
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
                                except Exception:
                                    if Parameters.DEBUG_MODE is True:
                                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", "Warning")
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
                                    Icon = self.ReturnCommandIcon(CommandName=CommandName)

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
                                            )

                                            # Add the ListWidgetItem to the correct ListWidget
                                            if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                                ListWidget_Commands.addItem(ListWidgetItem.clone())
                                            # Add the commandName to the shadowList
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
                                
                                    # Add the ListWidgetItem to the correct ListWidget
                                    if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                        ListWidget_Commands.addItem(ListWidgetItem.clone())
                                    # Add the commandName to the shadowList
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
                                
                                    # Add the ListWidgetItem to the correct ListWidget
                                    if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                        ListWidget_Commands.addItem(ListWidgetItem.clone())
                                    # Add the commandName to the shadowList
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
                                    
                                        # Add the ListWidgetItem to the correct ListWidget
                                        if not self.FindListWidgetItems(ListWidgetItem.clone(), ListWidget_Commands):
                                            ListWidget_Commands.addItem(ListWidgetItem.clone())
                                        # Add the commandName to the shadowList
                                        ShadowList.append(CommandName)

        if (ListWidget_WorkBenches.currentData(Qt.ItemDataRole.UserRole) == "All"):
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
            for item in self.listWidgetItems_NP:                          
                try:                       
                    listWidgetItems_NP.append(item.clone())
                    CommandName = item.data(Qt.ItemDataRole.UserRole)
                    command = Gui.Command.get(CommandName)
                    if (command is not None and len(command.getAction()) == 1) or CommandName.startswith("Std_Macro"):
                        listWidgetItems_DDB.append(item.clone())
                except Exception:
                    pass
            # replace the stored listwidget items with the new list                      
            self.listWidgetItems_NP = listWidgetItems_NP
            self.listWidgetItems_DDB = listWidgetItems_DDB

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
                
    
    def ReturnCommandIcon(self, CommandName: str, pixmap: str = "") -> QIcon:
        """_summary_

        Args:
            CommandName (str): Name of the command
            pixmap (str, optional): Add a pixmap as backup. Defaults to "".

        Returns:
            QIcon: the command icon.
        """
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon") 
        
        if CommandName is None or CommandName == "":
            return None
        
        # Define an empty icon
        Icon = QIcon()
        if os.path.exists(CommandName):
            Icon.addPixmap(QPixmap(CommandName))
        if Icon is None or (Icon is not None and Icon.isNull()): 
            pixmap = StandardFunctions.CommandInfoCorrections(CommandName)["pixmap"]
            Icon.addPixmap(QPixmap(CommandName))
        if Icon is None or (Icon is not None and Icon.isNull()): 
            # Try to get the icon from the icon list first. This list is created on load and is the fasted to read
            for item in self.List_CommandIcons:
                if item[0] is None:
                    continue
                if CommandName in item[0]:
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
                                StandardFunctions.Print(f"Ribbon UI: {fileName} created from resources", "Log")
                            return Icon
                        
                        if (str(CommandName).endswith("_ddb") and "dropdownButtons" in self.Dict_RibbonCommandPanel):
                            for (DropDownCommand,Commands) in self.Dict_RibbonCommandPanel["dropdownButtons"].items():
                                if DropDownCommand == CommandName and Commands[0][0] in fileName:
                                    Icon.addPixmap(QPixmap(os.path.join(root, fileName)))
                                    # Add the icons to open the dialog faster a second time
                                    item = [CommandName, Icon]
                                    self.List_CommandIcons.append(item)
                                    
                                    # Print a message when debug mode is enabled
                                    if Parameters.DEBUG_MODE:
                                        StandardFunctions.Print(f"Ribbon UI: {fileName} created from resources", "Log")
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
                                        StandardFunctions.Print(f"Ribbon UI: Icon for {Commands[0][0]} retrieved from FreeCAD", "Log")
                                    return Icon

                    if Icon is None or (Icon is not None and Icon.isNull()):
                        if Parameters.DEBUG_MODE is True:
                            StandardFunctions.Print(
                                f"An icon retrieved from data file for '{CommandName}'"
                            )
                        DataFile = os.path.join(
                            ConfigDirectory, "RibbonDataFile.dat"
                        )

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
                                            StandardFunctions.Print(f"Ribbon UI: Icon for {CommandName} retrieved from data file", "Log")

                                        # Add the icons to open the dialog faster a second time
                                        item = [IconItem[0], Icon]
                                        self.List_CommandIcons.append(item)
                                        
                                        return Icon
                            except Exception as e:
                                if Parameters.DEBUG_MODE is True:
                                    StandardFunctions.Print(
                                        f"Trying the get an icon for {CommandName}\n{e}",
                                        "Warning",
                                    )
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
                    if action is not None and (
                        action.icon() is not None and not action.icon().isNull()
                    ):
                        Commands.append(
                            [
                                f"{command.getInfo()['name']}, {i}",
                                "actionIcon",
                                action.text(),
                                action.text(),
                            ]
                        )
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
            # for ToolBar in self.List_IgnoredToolbars:
            #     if ToolBar == Name:
            #         IsIgnored = True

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
    
    def Dict_ReturnNewPanel(self, DictPanels: dict, WorkBenchName="Global", PanelDict="newPanels"):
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

    def List_ReturnNewPanel(self, DictPanels: dict, WorkBenchName="Global", PanelDict="newPanels"):
        Toolbars = []

        if WorkBenchName != "" or WorkBenchName is not None:
            if WorkBenchName != "NoneWorkbench":
                try:
                    for NewPanel in DictPanels[PanelDict][WorkBenchName]:
                        ListCommands = DictPanels[PanelDict][WorkBenchName][NewPanel]
                        if WorkBenchName == "Global":
                            WorkbenchTitle = WorkBenchName
                        else:
                            WorkbenchTitle = Gui.getWorkbench(WorkBenchName).MenuText

                        Toolbars.append(
                            [NewPanel, WorkbenchTitle, ListCommands, NewPanel]
                        )
                except Exception:
                    pass
        return Toolbars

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
            DestinationItem: QListWidgetItem = Value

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
                        if SourceItem.data(Qt.ItemDataRole.UserRole) == DestinationItem.data(Qt.ItemDataRole.UserRole):
                            SourceWidget.takeItem(i)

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

    def SortedPanelList(self, PanelList_RD: list, WorkBenchName):
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        
        JsonOrderList = []
        try:
            if (len(self.Dict_RibbonCommandPanel["workbenches"][WorkBenchName]["toolbars"]["order"]) > 0):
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
    
    def LoadPanels(self):
        # RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        
        self.form.CustomToolbarSelector_CP.clear()

        # -- Custom panel tab --
        self.form.CustomToolbarSelector_CP.addItem(
            translate("FreeCAD Ribbon", "New"), "new"
        )
        try:
            for WorkBenchName in self.Dict_RibbonCommandPanel["customToolbars"]:
                WorkBenchTitle = ""
                for WorkBenchItem in self.List_Workbenches:
                    if WorkBenchItem[0] == WorkBenchName:
                        WorkBenchTitle = WorkBenchItem[2]
                for CustomPanelTitle in self.Dict_RibbonCommandPanel["customToolbars"][
                    WorkBenchName
                ]:
                    if WorkBenchTitle != "":
                        self.form.CustomToolbarSelector_CP.addItem(
                            f'{CustomPanelTitle.replace("_custom", "")}, {WorkBenchTitle}'
                        )
        except Exception as e:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(
                    f"{e.with_traceback(e.__traceback__)}", "Warning"
                )
            pass
        return

    # endregion
    
def main():
    # Get the form
    Dialog = LoadDialog().form
    # Show the form
    Dialog.show()

class EventInspector_Ribbon_2(QObject):
    dragEntered = False
    widget = None
    pos = None
    ButtonPressed = False
    ButtonReleased = True
    MacroShortCutKey = ""
    MacroShortCutKeyModifier = ""
    
    def __init__(self, parent):
        super(EventInspector_Ribbon_2, self).__init__(parent)

    def eventFilter(self, obj, event: QEvent):
        # Detect mousebutton press. --------------------------------------------
        # This method is also compatible with PySide2
        #
        # Detect button press
        if event.type() == QEvent.Type.MouseButtonPress:
            if event.button() == Qt.MouseButton.LeftButton:
                self.ButtonPressed = True
        
        # Detect button release
        if event.type() == QEvent.Type.MouseButtonRelease:
            if event.button() == Qt.MouseButton.LeftButton:
                self.ButtonPressed = False
        # -----------------------------------------------------------------------
                
        if event.type() == QEvent.Type.Drop and self.dragEntered is True:
            count = 0
            parent = None
            panel = None
            if self.widget is not None:
                parent = self.widget.parent()
                while (count < 10):
                    if type(parent) is RibbonPanel:
                        panel = parent
                        break
                    # if type(parent) is CustomControls:
                    #     self.widget = parent
                        # break
                    else:
                        if parent is not None:
                            parent = parent.parent()
                    count = count + 1
                   
            # Get the mainwindow, the ribbon and the title
            mw = Gui.getMainWindow()
            RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
            if type(self.widget) is not QuickAccessToolButton and type(self.widget) is not RibbonPanel:
                if panel is not None:
                    # Remove the button from the panel
                    RibbonBar.RemoveButtonFromPanel(panel, self.widget)
                    self.dragEntered = False
                    event.accept()
                    return True              
            if type(self.widget) is QuickAccessToolButton:
                # Remove the button from the panel
                RibbonBar.RemoveButtonFromQuickAccess(self.widget, self.pos)
                self.dragEntered = False
                event.accept()
                return True
            if type(self.widget) is RibbonPanel:
                RibbonBar.RemovePanelFromDict(self.widget)
                self.dragEntered = False
            # return True
        # # Show the mainwindow after the application is activated
        if event.type() == QEvent.Type.DragEnter:
            self.dragEntered = True
            self.widget = event.source()
            # self.widget = self.widget.parent()
            self.pos= event.source().pos()
            event.accept()
        if event.type() == QEvent.Type.DragLeave:
            if self.widget is not None:
                self.widget = None
                self.pos = None
                self.dragEntered = False
            event.accept()
        if event.type() == QEvent.Type.Close:
            # Get the ribbon
            mw = Gui.getMainWindow()
            RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
                        
            # Get the timer and stop it
            Timer = mw.findChild(QTimer, "Timer_1")
            if Timer is not None:
                Timer.stop()

            # Handle the close funcion here. This works with all OS and wayland
            with QScopedCursorOverride():
                # Go throug the customized categories and rollback any changes 
                if not RibbonBar.OkClicked: 
                    RibbonBar.handleContextMenuAction("Cancel")
                    # Clear the lists
                    RibbonBar.CustomizedCategories.clear()
                    RibbonBar.CancelClicked.clear()
                    # # Close the form
                    # RibbonBar.AddCommandsDialog.close()
            return True

        return False

class EventFilter_Macro(QObject):
    def __init__(self, parent):
        super(EventFilter_Macro, self).__init__(parent)

    def eventFilter(self, obj, event: QEvent):
        if event.type() == QEvent.Type.KeyPress:
            if event.matches(QKeySequence.StandardKey.Paste):
                return True
            if event.matches(QKeySequence.StandardKey.Backspace) or event.matches(QKeySequence.StandardKey.Delete):
                obj.clear()
                return True
                
            # if modifiers are set, store its name
            MacroShortCutKeyModifier = ""
            if event.modifiers():                
                # Get the name of modifier key
                for keyModifierName, keyModifierItem in Qt.KeyboardModifier._member_map_.items():
                    if event.modifiers() == keyModifierItem:
                        MacroShortCutKeyModifier = keyModifierName.removesuffix("Modifier")
            
            # Get the key name
            for keyName, keyItem in Qt.Key._member_map_.items():
                if event.key() == keyItem and keyName.split("_")[1].lower() != MacroShortCutKeyModifier.lower():
                    MacroShortCutKey = keyName.split("_")[1]                 
                    text = MacroShortCutKey.upper()
                    if len(text) > 1:
                        return True
                                        
                    if MacroShortCutKeyModifier != "":                                    
                        if "control" in MacroShortCutKeyModifier.lower():
                            MacroShortCutKeyModifier = "CTRL"
                        if "shift" in MacroShortCutKeyModifier.lower():
                            MacroShortCutKeyModifier = "SHFT"
                        if "alt" in MacroShortCutKeyModifier.lower():
                            MacroShortCutKeyModifier = "ALT"
                        
                        text = f"{MacroShortCutKeyModifier}+{MacroShortCutKey.upper()}"
                    else:
                        text = text[0]
                    obj.setText(text)
                    return True
            return QObject.eventFilter(self, obj, event) 

        
        if event.type() == QEvent.Type.KeyRelease:
            if event.matches(QKeySequence.StandardKey.Copy):
                obj.setText("CTRL+C")
            if event.matches(QKeySequence.StandardKey.Paste):
                obj.setText("CTRL+V")
            if event.matches(QKeySequence.StandardKey.Cut):
                obj.setText("CTRL+X")
        return QObject.eventFilter(self, obj, event)
