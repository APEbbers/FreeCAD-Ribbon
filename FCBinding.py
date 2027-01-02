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
from pathlib import Path
import subprocess
import traceback

from PySide.QtGui import (
    QDragEnterEvent,
    QDragLeaveEvent,
    QDragMoveEvent,
    QDropEvent,
    QContextMenuEvent,
    QMouseEvent,
    QCloseEvent,
    QIcon,
    QAction,
    QPixmap,
    QScrollEvent,
    QKeyEvent,
    QActionGroup,
    QRegion,
    QFont,
    QColor,
    QStyleHints,
    QFontMetrics,
    QTextOption,
    QTextItem,
    QPainter,
    QKeySequence,
    QShortcut,
    QCursor,
    QGuiApplication,
    QDrag,
    QScreen,
    QPen,
    QStandardItemModel,
    QStandardItem,
    QPalette,    
    )
from PySide.QtWidgets import (
    QCheckBox,
    QFrame,
    QLineEdit,
    QSpinBox,
    QTextEdit,
    QToolButton,
    QToolBar,
    QSizePolicy,
    QDockWidget,
    QWidget,
    QMenuBar,
    QMenu,
    QMainWindow,
    QLayout,
    QSpacerItem,
    QLayoutItem,
    QGridLayout,
    QScrollArea,
    QTabBar,
    QWidgetAction,
    QStylePainter,
    QStyle,
    QProxyStyle,
    QStyleOptionButton,
    QStyleOptionComboBox,
    QPushButton,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QToolTip,
    QWidgetItem,
    QTreeWidget,
    QApplication,
    QStatusBar,
    QStyleOption,
    QDialog,
    QListWidget,
    QListWidgetItem,
    QAbstractButton,
    QStackedWidget,    
    QStyleOptionTab,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QCompleter,
    QTabWidget,
    QStyleOptionComplex,
)
from PySide.QtCore import (
    Qt,
    QTimer,
    Signal,
    QObject,
    QMetaMethod,
    SIGNAL,
    QEvent,
    QMetaObject,
    QCoreApplication,
    QSize,
    Slot,
    QRect,
    QPoint,
    QSettings,
    QSignalBlocker,
    QMimeData,
    QEventLoop,    
    QAbstractItemModel,
    QMargins,
)
import CustomWidgets
from CustomWidgets import (
    CustomControls, 
    DragTargetIndicator, 
    Toggle, 
    ToggleAction, 
    CheckBoxAction, 
    SpinBoxAction, 
    ComboBoxAction, 
    CustomSeparator, 
    QuickAccessToolButton, 
    QuickAccessSeparator,
    RightToolButton,
    LineEditAction,
    ButtonAction,
    StayOpenMenu,
    PlainTextEditAction,
)
import json
import os
import sys
import webbrowser
import LoadDesign_Ribbon
import Parameters_Ribbon
from Parameters_Ribbon import Parameters
import LoadSettings_Ribbon
import LoadLicenseForm_Ribbon
import LoadAddCommands
import LoadLayoutIntroDialog
import LoadTabGroupDialog
import CacheFunctions
import Standard_Functions_Ribbon as StandardFunctions
from Standard_Functions_Ribbon import CommandInfoCorrections, QScopedCursorOverride
import Serialize_Ribbon
import Standard_Functions_Ribbon
import StyleMapping_Ribbon
import platform
from datetime import datetime
import shutil
import time
from matplotlib.colors import to_rgba, to_rgb

# import Ribbon. This contains the ribbon commands for FreeCAD
import RibbonUI

# Get the resources
ConfigDirectory = Parameters.CONFIG_DIR
pathIcons = Parameters.ICON_LOCATION
pathStylSheets = Parameters.STYLESHEET_LOCATION
pathUI = Parameters.UI_LOCATION
pathScripts = os.path.join(ConfigDirectory, "Scripts")
pathPackages = os.path.join(os.path.dirname(__file__), "Resources", "packages")
pathLayouts = os.path.join(os.path.dirname(__file__), "Resources", "Layouts")
pathBackup = Parameters.BACKUP_LOCATION
sys.path.append(ConfigDirectory)
sys.path.append(pathIcons)
sys.path.append(pathStylSheets)
sys.path.append(pathUI)
sys.path.append(pathPackages)
sys.path.append(pathBackup)

translate = App.Qt.translate

import pyqtribbon_local as pyqtribbon
from pyqtribbon_local.ribbonbar import RibbonMenu, RibbonBar, RibbonTitleWidget, RibbonApplicationButton
from pyqtribbon_local.panel import RibbonPanel, RibbonPanelItemWidget, RibbonPanelTitle
from pyqtribbon_local.toolbutton import RibbonToolButton, RibbonButtonStyle
from pyqtribbon_local.separator import RibbonSeparator
from pyqtribbon_local.category import RibbonCategory, RibbonCategoryLayoutButton, RibbonNormalCategory, RibbonContextCategory

# Get the main window of FreeCAD
mw: QMainWindow = Gui.getMainWindow()

# Define a timer
Timer = QTimer()

# Write all settings, if they are not present yet
Parameters_Ribbon.Settings.WriteMissingSettings(Parameters_Ribbon.Settings)

class ModernMenu(RibbonBar):
    """
    Create ModernMenu QWidget.
    """

    # region - class parameters
    # Add workbenches that need to be loaded first or early here
    WBtoLoadFirst = ["BillOfMaterialsWB"]
    
    # Add panels that needs to be excluded. Like the "NxtToolbarDropStrip" panel
    ExcludedPanels = ["NxtToolbarDropStrip"]
    
    # The datafile version is set in LoadDesign.py
    DataFileVersion = CacheFunctions.DataFileVersion
    
    # Set the default button style
    DefaultButtonStyle = "small"
        
    # Define a placeholder for the repro adress
    ReproAdress: str = ""
    HelpAdress: str = ""
    LatestVersion: str = ""
    # Placeholders for building the ribbonbar
    ribbonStructure = {}
    wbNameMapping = {}
    isWbLoaded = {}
    MainWindowLoaded = False
    LeaveEventEnabled = True
    
    # define a placeholder for the CommitID
    CommitID = ""
    branch = ""

    # use icon size from FreeCAD preferences
    iconSize = Parameters.ICON_SIZE_SMALL
    ApplicationButtonSize = Parameters.APP_ICON_SIZE
    # QuickAccessButtonSize = Parameters.QUICK_ICON_SIZE    
    QuickAccessButtonSize = Parameters.ICON_SIZE_SMALL 
    TabBar_Size = Parameters.FONTSIZE_TABS + 6
    LargeButtonSize = Parameters.ICON_SIZE_LARGE
    
    # Define a placeholder for the ribbon height
    RibbonHeight = 0

    # Create an offset for the panelheight. This is used for creating space for the panel titles
    PanelHeightOffset = Parameters.PANEL_HEIGHT_OFFSET
    # Create an offset for the whole ribbon height
    RibbonOffset = (
        20 + QuickAccessButtonSize * 2
    )  # Set to zero to hide the panel titles

    # Set the minimum height for the ribbon
    RibbonMinimalHeight = QuickAccessButtonSize + TabBar_Size + Parameters.RIBBON_MINIMUM_HEIGHT    
    # RightToolBarButtonSize = Parameters.RIGHT_ICON_SIZE  # Is overruled
    RightToolBarButtonSize = QuickAccessButtonSize

    # Declare the right padding for dropdown menus
    PaddingRight = 10
    
    # Declare the spacing between buttons
    ButtonSpacing = Parameters.BUTTON_SPACING
    
    # Declare the alignment of the buttons
    ButtonAlignment = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
    
    # Declare the top and bottom margin for the tabbar (category)
    TopMargin = 3
    BottomMargin = 0
    
    # Declare a value for storing the panel title widget height
    panelTitleheight = 0
    
    # Set the value for the menubutton width
    MenuButtonSpace = 12

    # Create the lists and ditcs for the lists in the ribbon structure, 
    ignoredToolbars = []
    iconOnlyToolbars = []
    quickAccessCommands = []
    ignoredWorkbenches = []
    customToolbars = {}
    dropdownButtons = {}
    newPanels = {}

    # Create the list for the commands and workbenches
    List_Commands = []
    List_Workbenches = []

    # Create the lists for the deserialized icons
    List_CommandIcons = []
    List_WorkBenchIcons = []

    # Declare the custom overlay function states
    OverlayToggled = False
    OverlayToggled_Left = False
    OverlayToggled_Right = False
    OverlayToggled_Top = False
    OverlayToggled_Bottom = False
    TransparancyToggled = False

    # Define the menus
    RibbonMenu = QMenu()
    HelpMenu = QMenu()
    SettingsMenu = QMenu()
    SetLayoutsMenu = QMenu()
    OverlayMenu = None
    AccessoriesMenu = None
    DesignButton = None
    CustomizeRibbonButton = None

    # Define the versions for update and developments
    UpdateVersion = ""
    DeveloperVersion = ""

    # Define a boolan to detect if an menu is entered.
    # used to keep the ribbon unfolded, when clicking on a dropdown menu
    MenuEntered = False

    # Store a value when the ribbon is loaded
    # used to hide the ribbon on startup
    isLoaded = False

    # Used for a message when a datafile update is needed.
    LayoutMenuShortCut = ""

    # Define a indictor for wether the design menu is loaded or not.
    DesignMenuLoaded = False

    # Define a indictor for wether beta functions are enabled
    BetaFunctionsEnabled = False

    # Define a indictor for wether the customize enviroment is enabled
    CustomizeEnabled = False
    # a action list for the right click event in the customize enviroment.
    # Used to store the button states
    actionList = []
    
    # Create a dict for the active workbench only
    workBenchDict = {}
    
    # Create a empty context menu
    contextMenu = None
    
    # Create a holder for the last customized workbench
    LastCustomized = []
    
    # Create a list for panels that have a option button which have to be restored when exitiing the customisation enviroment
    longPanels = []
    
    # Create a dict to store the buttonstates in
    ButtonState = {}
    
    # Define a placeholder for the AddButton Dialog
    AddCommandsDialog = None
    
    # Create a list for new dragged buttons
    newButtons = []
    
    # Create a list to store the pin buttons off each category
    pinButtonList = []
    
    # Store the number of rows for each wb
    MaxRowsPerWB = {}
    
    # Create variant to store a custom offset for the ribbon
    CustomizeOffset = 0
    
    # Set a value for the titlebar height if the ribbon is floating
    FloatingTitleBarHeight = 20
    
    # Create a list for customized categories
    CustomizedCategories = []
    
    # Create a signal to indicate that there is a different tab active.
    TabChanged = Signal()
    
    # store the CentralWidget width
    CentralWidgetWidth = None
    
    # Define panel lists for the customise enviroment
    HiddenPanels = []
    RemovedPanels = []
    AddedPanels = []
    CustomPanelsToRestore = []
    OriginalPanelsToRemove = []
    CurrentMacroButtons = {}
    QuickAccessButtonsToReverse = []
    
    # Define a variable for storing the current category when the customise enviroment is activated
    CurrentCategoryToRestore = None
    
    # Definitions for the tabgroup functions
    AddToTabGroupAct = None
    RemoveFromTabGroupAct = None
    ComboBox = None
    DeleteButton = None
    
    # Create a list to hide toolbars that appear on top and needs to be hidden
    ToolBarsToHide = []
    
    # Set the parameter for locking toolbars
    toolbarsLocked = True
    
    # Set a placeholder for the tabgroup dialog
    TabGroupDialog = None
    # endregion

    def __init__(self):
        """
        Constructor
        """
        super().__init__(title="")
        self.setObjectName("Ribbon")

        # Initual settings -------------------------------------------------------------------------------------------------
        # Enable dragdrop
        self.setAcceptDrops(True)

        # Set the tabBar proerties
        self.tabBar().setAcceptDrops(True)
        self.tabBar().setChangeCurrentOnDrag(False)
        
        # Set the quickaccess toolbar properties
        self._titleWidget.quickAccessToolBar().setAcceptDrops(True)

        # connect the signals
        self.connectSignals()
                
        # Set the default button style
        if Parameters_Ribbon.Settings.GetStringSetting("Layout") == "LargeAndMedium" or Parameters_Ribbon.Settings.GetStringSetting("Layout") == "AllMedium":
            self.DefaultButtonStyle = "medium"
        else:
            self.DefaultButtonStyle = "small"
        # ------------------------------------------------------------------------------------------------------------------

        # Correct the tooltips for the panels ------------------------------------------------------------------------------
        styleSheet_ToolTip = """\nQToolTip {
                        background-color: #FFFFE1;
                        color: black;
                        border: black solid 1px;
                        border-radius: 2px;
                        }"""
        DockWidgets = mw.findChildren(QDockWidget)
        for DockWidget in DockWidgets:
            for child in DockWidget.children():                
                if child.objectName() == "OverlayTitle":
                    OverlayButton = child.findChild(QToolButton, "OBTN Overlay")
                    OverlayButton.setStyleSheet(OverlayButton.styleSheet() + styleSheet_ToolTip)
                    
                    FloatButton = child.findChild(QToolButton, "OBTN Float")
                    FloatButton.setStyleSheet(FloatButton.styleSheet() + styleSheet_ToolTip)
                    
                    CloseButton = child.findChild(QToolButton, "OBTN Close")
                    CloseButton.setStyleSheet(CloseButton.styleSheet() + styleSheet_ToolTip)
        
        TabWidgets = mw.findChildren(QTabWidget)
        for child in TabWidgets:
            if child.objectName() == "OverlayLeft" or child.objectName() == "OverlayRight" or child.objectName() == "OverlayBottom" or child.objectName() == "OverlayTop":
                for action in child.actions():
                    action.associatedObjects()[1].setStyleSheet(styleSheet_ToolTip + action.associatedObjects()[1].styleSheet())
        
        # ------------------------------------------------------------------------------------------------------------------
        
        # Print the info about installed and latest version ----------------------------------------------------------------
        # Get the address of the repository address
        PackageXML = os.path.join(os.path.dirname(__file__), "package.xml")
        self.ReproAdress = StandardFunctions.ReturnXML_Value(
            PackageXML, "url", "type", "repository"
        )
        LocalVersion = StandardFunctions.ReturnXML_Value(
            PackageXML, "version",
        )
        if self.ReproAdress != "":
            StandardFunctions.Print(translate("FreeCAD Ribbon", "Ribbon UI: ") + self.ReproAdress)
            StandardFunctions.Print(translate("FreeCAD Ribbon", "Ribbon UI: Installed version: ") + str(LocalVersion))
        
        # Get the location of the help documentation
        PackageXML = os.path.join(os.path.dirname(__file__), "package.xml")
        self.HelpAdress = StandardFunctions.ReturnXML_Value(
            PackageXML, "url", "type", "website"
        )
        # Store the commit id
        # Try first to read from the local folder in case the repository is cloned
        self.branch = ""
        self.CommitID = "" 
        # if there is no commitID, get the commitID from the shipped info
        if self.CommitID == "":
            with open(os.path.join(os.path.dirname(__file__), "Resources", "GitInfo", "version_main"), "r") as fd:
                line = fd.readlines()[0]
                self.CommitID = line[:10]
        # if there is no branch, get the branch from the version info
        if self.branch == "":
            self.branch = "main"
            if LocalVersion.endswith("dev"):
                self.branch = "Develop"
                with open(os.path.join(os.path.dirname(__file__), "Resources", "GitInfo", "version_Develop"), "r") as fd:
                    line = fd.readlines()[0]
                    self.CommitID = line[:10]
        # ------------------------------------------------------------------------------------------------------------------     

        # Read all data files and fill the lists and dicts -----------------------------------------------------------------
        #
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["quickAccessCommands"], default=[])
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["ignoredToolbars"], default=[])
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["ignoredWorkbenches"], default=[])
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["iconOnlyToolbars"], default=[])
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["newPanels"], default={})
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["customToolbars"], default={})
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["dropdownButtons"], default={})
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["ToolBarStates"], endEmpty=True)
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["PanelStates"], endEmpty=True)
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["tabGroups"], default={})
        #
        # read ribbon structure from JSON file
        if os.path.exists(Parameters.RIBBON_STRUCTURE_JSON) is False:
            #Create the new folder for the data
            if not os.path.exists(ConfigDirectory):
                os.makedirs(ConfigDirectory)
            Parameters.RIBBON_STRUCTURE_JSON = os.path.join(ConfigDirectory, "RibbonStructure.json")        
        with open(Parameters.RIBBON_STRUCTURE_JSON, "r") as file:
            self.ribbonStructure.update(json.load(file))
                
        # Check the ribbon structure and correct it if needed
        self.CleanRibbonStructure()
        self.UpdateToolBar_Keys()
        
        # Add the group "All" to the ribbonStructure or update it if present
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["tabGroups","All"], default={})
        wbList = []
        for WorkBenchName in Gui.listWorkbenches():
            wbList.append(WorkBenchName)
        self.ribbonStructure["tabGroups"]["All"] = wbList
        # Writing to ribbonStructure.json
        JsonFile = Parameters.RIBBON_STRUCTURE_JSON
        with open(JsonFile, "w") as outfile:
            json.dump(self.ribbonStructure, outfile, indent=4)
        
        # Set allowed areas for toolbars
        toolBars = mw.findChildren(QToolBar)
        for toolBar in toolBars:
            toolBar.setAllowedAreas(Qt.ToolBarArea.LeftToolBarArea|Qt.ToolBarArea.RightToolBarArea|Qt.ToolBarArea.BottomToolBarArea)
        # Hide the toolbars at the top of the window
        self.hideClassicToolbars()
        
        # Add disabled workbenches to the ignoredWorkbenches list
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["ignoredWorkbenches"], default=[])
        # Reset the list
        self.ribbonStructure["ignoredWorkbenches"].clear()
        # Read the preferences
        preferences = App.ParamGet("User parameter:BaseApp/Preferences/Workbenches/")
        disabledWB_String = preferences.GetString("Disabled")
        disabledWB_List = disabledWB_String.split(",")
        # if there are disabled workbenches add them to the ignored workbench list
        if len(disabledWB_List) > 0:
            for workbenchName in disabledWB_List:
                if workbenchName != "":
                    workbench = None
                    try:
                        workbench = Gui.getWorkbench(workbenchName)
                    except Exception:
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                        pass
                    if workbench is not None and workbench.MenuText.replace("&", "") not in self.ribbonStructure["ignoredWorkbenches"]:
                        self.ribbonStructure["ignoredWorkbenches"].append(workbench.MenuText.replace("&", ""))
        
        # Read a lighter version of the datafile used with the dialogs for icons
        DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
        if os.path.exists(DataFile) is True:
            Data = {}
            # read ribbon structure from JSON file
            with open(DataFile, "r") as file:
                Data.update(json.load(file))
            file.close()
            try:
                # Load the list of commands
                self.List_Commands = Data["List_Commands"]
                self.List_Workbenches = Data["List_Workbenches"]
            except:  # noqa: E722
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')

        # If workbenches are not present in the ribbon structure, something went wrong.
        # Re-create the workbech structure
        if not "workbenches" in self.ribbonStructure or bool(self.ribbonStructure["workbenches"] is False):            
            for InstalledWB in Gui.listWorkbenches():
                if "ignoredWorkbenches" in self.ribbonStructure and InstalledWB not in self.ribbonStructure["ignoredWorkbenches"]:
                    StandardFunctions.add_keys_nested_dict(self.ribbonStructure,["workbenches", InstalledWB], True)
            StandardFunctions.Print(translate("FreeCAD Ribbon", "Ribbon UI: The workbench dict was empty. A new dict is created"), 'Warning')           
        
        # Convert the ribbonstructure for older versions of FreeCAD
        if int(App.Version()[0]) == 0 or (int(App.Version()[0]) == 1 and int(App.Version()[1]) == 0):
            self.ConvertRibbonStructure(checkFCVersion=False, RestartFreeCAD=False)
        else:
            if (
                StandardFunctions.checkFreeCADVersion(
                    Parameters.FreeCAD_Version["mainVersion"],
                    Parameters.FreeCAD_Version["subVersion"],
                    Parameters.FreeCAD_Version["patchVersion"],
                    Parameters.FreeCAD_Version["gitVersion"],
                )
                is True
            ):
                self.ConvertRibbonStructure()
        
        # check the language and remove texts from the ribbonstructure if the language does not match
        self.CheckLanguage()
        # ------------------------------------------------------------------------------------------------------------------     
        
        # Add special Ribbon panels based on settings ----------------------------------------------------------------------
        #
        # if FreeCAD is version 0.21 create a custom toolbar "Individual Views"
        if int(App.Version()[0]) == 0 and int(App.Version()[1]) <= 21:
            StandardFunctions.CreateToolbar(
                Name="Individual views",
                WorkBenchName="Global",
                ButtonList=[
                    "Std_ViewIsometric",
                    "Std_ViewRight",
                    "Std_ViewLeft",
                    "Std_ViewFront",
                    "Std_ViewRear",
                    "Std_ViewTop",
                    "Std_ViewBottom",
                ],
            )
        if int(App.Version()[0]) == 1 and int(App.Version()[1]) >= 0:
            StandardFunctions.RemoveWorkBenchToolbars(
                Name="Individual views",
                WorkBenchName="Global",
            )

        # Check there is a custom toolbar "views - ribbon". If so, remove it
        if Parameters_Ribbon.Settings.GetBoolSetting("RibbonViewRemoved") is False:
            StandardFunctions.RemoveWorkBenchToolbars(
                Name="Views - Ribbon",
                WorkBenchName="Global",
            )
        Parameters_Ribbon.Settings.SetBoolSetting("RibbonViewRemoved", True)
        # Check there is a custom toolbar "Tools". If so, remove it
        if Parameters_Ribbon.Settings.GetBoolSetting("ToolsRemoved") is False:
            StandardFunctions.RemoveWorkBenchToolbars(
                Name="Tools",
                WorkBenchName="Global",
            )
        Parameters_Ribbon.Settings.SetBoolSetting("ToolsRemoved", True)

        # Add a toolbar "Views - Ribbon"
        #
        PreferredToolbar = Parameters_Ribbon.Settings.GetIntSetting("Preferred_view")
        # Create a key if not present
        if PreferredToolbar == 2:
            StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["newPanels", "Global", "Views - Ribbon_newPanel"],default=[] )
            self.ribbonStructure["newPanels"]["Global"]["Views - Ribbon_newPanel"] = [
                ["Std_ViewGroup", "Standard"],
                ["Std_ViewFitAll", "Standard"],
                ["Std_ViewFitSelection", "Standard"],
                ["Std_ViewZoomOut", "Standard"],
                ["Std_ViewZoomIn", "Standard"],
                ["Std_ViewBoxZoom", "Standard"],
                ["Std_AlignToSelection", "Standard"],
                ["Part_SelectFilter", "Standard"],
            ]
        else:
            try:
                if (
                    "Views - Ribbon_newPanel"
                    in self.ribbonStructure["newPanels"]["Global"]
                ):
                    del self.ribbonStructure["newPanels"]["Global"][
                        "Views - Ribbon_newPanel"
                    ]
            except:  # noqa: E722
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            
        # # Add a toolbar "tools"
        #
        UseToolsPanel = Parameters_Ribbon.Settings.GetBoolSetting("UseToolsPanel")
        # Create a key if not present
        try:
            NeedsUpdating = False
            if "Tools_newPanel" in self.ribbonStructure["newPanels"]["Global"]:
                for item in self.ribbonStructure["newPanels"]["Global"][
                    "Tools_newPanel"
                ]:
                    if item[1] != "Standard":
                        NeedsUpdating = True
            if (
                "Tools_newPanel" not in self.ribbonStructure["newPanels"]["Global"]
                and UseToolsPanel is True
            ) or NeedsUpdating is True:
                StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["newPanels", "Global", "Tools_newPanel"], default=[])
                self.ribbonStructure["newPanels"]["Global"]["Tools_newPanel"] = [
                    ["Std_Measure", "Standard"],
                    ["Std_UnitsCalculator", "Standard"],
                    ["Std_Properties", "Standard"],
                    ["Std_BoxElementSelection", "Standard"],
                    ["Std_BoxSelection", "Standard"],
                    ["Std_WhatsThis", "Standard"],
                ]
            if UseToolsPanel is False and "Tools_newPanel" in self.ribbonStructure["newPanels"]["Global"]:
                panelDict = StandardFunctions.remove_keys_with_values(self.ribbonStructure["newPanels"]["Global"], "Tools_newPanel")
                self.ribbonStructure["newPanels"]["Global"] = panelDict
                
        except:  # noqa: E722
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')

        # Set the preferred toolbars
        PreferredToolbar = Parameters_Ribbon.Settings.GetIntSetting("Preferred_view")
        ListIgnoredToolbars: list = self.ribbonStructure["ignoredToolbars"]
        # check if the toolbar is already ignored
        View_Inlist = False
        ViewsRibbon_Inlist = False
        IndividualViews_Inlist = False
        for ToolBar in ListIgnoredToolbars:
            if ToolBar == "View":
                View_Inlist = True
            if ToolBar == "Views - Ribbon":
                ViewsRibbon_Inlist = True
            if ToolBar == "Individual views":
                IndividualViews_Inlist = True

        if PreferredToolbar == 0:
            if View_Inlist is False:
                ListIgnoredToolbars.append("View")
            if ViewsRibbon_Inlist is False:
                ListIgnoredToolbars.append("Views - Ribbon")
            if "Individual views" in ListIgnoredToolbars:
                ListIgnoredToolbars.remove("Individual views")
        if PreferredToolbar == 1:
            if IndividualViews_Inlist is False:
                ListIgnoredToolbars.append("Individual views")
            if ViewsRibbon_Inlist is False:
                ListIgnoredToolbars.append("Views - Ribbon")
            if "View" in ListIgnoredToolbars:
                ListIgnoredToolbars.remove("View")
        if PreferredToolbar == 2:
            if IndividualViews_Inlist is False:
                ListIgnoredToolbars.append("Individual views")
            if View_Inlist is False:
                ListIgnoredToolbars.append("View")
            if "Views - Ribbon" in ListIgnoredToolbars:
                ListIgnoredToolbars.remove("Views - Ribbon")
        if PreferredToolbar == 3:
            if IndividualViews_Inlist is False:
                ListIgnoredToolbars.append("Individual views")
            if View_Inlist is False:
                ListIgnoredToolbars.append("View")
            if ViewsRibbon_Inlist is False:
                ListIgnoredToolbars.append("Views - Ribbon")
        self.ribbonStructure["ignoredToolbars"] = ListIgnoredToolbars

        # write the change to the json file
        # Writing to sample.json
        with open(Parameters.RIBBON_STRUCTURE_JSON, "w") as outfile:
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print("Ribbon UI: RibbonStructure is updated with prefered panels")
            json.dump(self.ribbonStructure, outfile, indent=4)
        outfile.close()
        # ------------------------------------------------------------------------------------------------------------------     
        
        # Do some checking and take measures so that everything will be loaded ---------------------------------------------
        #
        # Activate the workbenches used in the new panels otherwise the panel stays empty
        try:
            for WorkBenchName in self.ribbonStructure["newPanels"]:
                for NewPanel in self.ribbonStructure["newPanels"][WorkBenchName]:
                    # Get the commands from the custom panel
                    Commands = self.ribbonStructure["newPanels"][WorkBenchName][
                        NewPanel
                    ]

                    # Get the command and its original toolbar
                    for CommandItem in Commands:
                        if (
                            CommandItem[1] != "General"
                            and CommandItem[1] != "Global"
                            and CommandItem[1] != "Standard"
                        ):
                            # Activate the workbench if not loaded
                            Gui.activateWorkbench(CommandItem[1])
                            self.isWbLoaded[CommandItem[1]] = True
        except:  # noqa: E722
            e = traceback.format_exc()
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: New panels have wrong format. Please create them again!\n{e}", 'Error')

        # Activate the workbenches used in the dropdown buttons otherwise the button stays empty
        try:
            for DropDownCommand, Commands in self.ribbonStructure["dropdownButtons"].items():  # noqa: PERF102
                for CommandItem in Commands:
                    if (
                        CommandItem[1] != "General"
                        and CommandItem[1] != "Global"
                        and CommandItem[1] != "Standard"
                    ):
                        # Activate the workbench if not loaded
                        Gui.activateWorkbench(CommandItem[1])
                        self.isWbLoaded[CommandItem[1]] = True
        except:  # noqa: E722
            e = traceback.format_exc()
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: Dropdownbuttons have wrong format. Please create them again!\n{e}", 'Error')

        # Check if there is a new version
        # Get the latest version
        try:
            # User = "apebbers"
            User = "APEbbers"
            Repo = "FreeCAD-Ribbon"
            Branch = "main"
            File = "package.xml"
            ElementName = "version"
            attribKey = ""
            attribValue = ""
            # host: str ="https://codeberg.org"
            host = "https://github.com"
            self.LatestVersion = StandardFunctions.ReturnXML_Value_Git(
                User=User, Repository=Repo, Branch=Branch, File=File, ElementName=ElementName, attribKey=attribKey, attribValue=attribValue, host=host
            )
            StandardFunctions.Print(translate("FreeCAD Ribbon", "Ribbon UI: Latest released version: ") + str(self.LatestVersion))
            # Get the current version
            PackageXML = os.path.join(os.path.dirname(__file__), "package.xml")
            CurrentVersion = StandardFunctions.ReturnXML_Value(
                PackageXML, "version"
            )
            if CurrentVersion is None:
                CurrentVersion = ""
            # Check if you are on a developer version. If so set developer version
            if CurrentVersion.lower().endswith("dev"):
                self.DeveloperVersion = CurrentVersion
                self.UpdateVersion = ""
            # If you are not on a developer version, check if you have the latest version
            if CurrentVersion.lower().endswith("dev") is False:
                if self.LatestVersion is not None:
                    # Create arrays from the versions
                    LatestVersionArray = self.LatestVersion.split(".")
                    CurrentVersionArray = CurrentVersion.split(".")

                    # Set the length to the shortest lenght
                    ArrayLenght = len(LatestVersionArray)
                    if len(CurrentVersionArray) < ArrayLenght:
                        ArrayLenght = len(CurrentVersionArray)

                    # Check per level if the latest version has the highest number
                    # if so set update version
                    for i in range(ArrayLenght):
                        if LatestVersionArray[i] > CurrentVersionArray[i]:
                            self.UpdateVersion = self.LatestVersion
        except:  # noqa: E722
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            pass
        # ------------------------------------------------------------------------------------------------------------------     

        # Create the ribbon ------------------------------------------------------------------------------------------------
        self.CreateMenus()  # Create the menus
        self.createModernMenu()  # Create the ribbon
        
        # Set the custom stylesheet
        self.StyleSheet = Path(Parameters.STYLESHEET).read_text()
        # Set the tooltip colors, so that they are uniform accros FreeCAD.
        mw.setStyleSheet("""QToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }""")
        # modify the stylesheet to set the border and background for a toolbar and menu
        hexColor = StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
        hexColorTab = StyleMapping_Ribbon.ReturnStyleItem(
            "Background_Color", True, True
        )
        if Parameters.ENABLE_BACKGROUND_COLOR_TITLEBAR is True:                        
            self.quickAccessToolBar().setStyleSheet("background: " + hexColor + ";")
            self.rightToolBar().setStyleSheet("background: " + hexColor + ";")

            StyleSheet_Addition_TitleWidget = "RibbonTitleWidget {background: " + Parameters.COLOR_BACKGROUND_TITLEBAR + ";}"
            self.StyleSheet = self.StyleSheet + StyleSheet_Addition_TitleWidget
        if Parameters.ENABLE_BACKGROUND_COLOR_TAB is True:            
            hexColorTab = Parameters.COLOR_BACKGROUND_TABS
            StyleSheet_Addition_Tabs = "QTabBar::tab {background: " + hexColorTab + ";}"
            self.StyleSheet = self.StyleSheet + StyleSheet_Addition_Tabs
            self.setStyleSheet(self.StyleSheet)
        if (
            hexColor is not None
            and hexColor != ""
            and Parameters.ENABLE_BACKGROUND_COLOR is True
        ):
            # Set the quickaccess toolbar background color. This fixes a transparant toolbar.
            self.quickAccessToolBar().setStyleSheet(
                "QToolBar {background: " + hexColor + ";}"
            )
            self.tabBar().setStyleSheet("QTabBar: {background: " + hexColorTab + ";}")
            
            # Set the background color. This fixes transparant backgrounds when FreeCAD has no stylesheet
            StyleSheet_Addition_Tabs = (
                "\n\nQToolButton {background: solid " + hexColor + ";}"
            )
            StyleSheet_Addition_2 = (
                "\n\nRibbonBar {border: none;background: solid "
                + hexColor
                + ";color: "
                + hexColor
                + ";}"
            )
            self.StyleSheet = StyleSheet_Addition_2 + self.StyleSheet + StyleSheet_Addition_Tabs
        self.setStyleSheet(self.StyleSheet)

        # If the text for the tabs is set to be disabled, update the stylesheet
        if Parameters.TABBAR_STYLE == 1:
            StyleSheet_Addition_3 = (
                """QTabBar::tab {
                    background: """
                + StyleMapping_Ribbon.ReturnStyleItem(
                    "Background_Color_Hover", True, True
                )
                + """;color: """
                + StyleMapping_Ribbon.ReturnStyleItem(
                    "Background_Color_Hover", True, True
                )
                + """;min-width: """
                + str(self.TabBar_Size-3)
                + """px;
                            max-width: """
                + str(self.TabBar_Size-3)
                + """px;
                            padding-left: 6px;
                            padding-right: 3px;
                            margin: 3px
                        }"""
            )
            self.StyleSheet = StyleSheet_Addition_3 + self.StyleSheet
            self.setStyleSheet(self.StyleSheet)
            self.StyleSheet = StyleSheet_Addition_3 + self.StyleSheet
            self.setStyleSheet(self.StyleSheet)

        # Add an addition for selected tabs
        StyleSheet_Addition_4 = (
            """QTabBar::tab:selected, QTabBar::tab:hover {
                background: """
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
            + """;}"""
        )
        # If the tabs are set to icon only, set the text to the hover background color also
        if Parameters.TABBAR_STYLE == 1:
            StyleSheet_Addition_4 = (
                """QTabBar::tab:selected, QTabBar::tab:hover {
                background: """
                + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                + """;color: """
                + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                + """;}"""
            )
        self.StyleSheet = StyleSheet_Addition_4 + self.StyleSheet
        self.setStyleSheet(self.StyleSheet)

        # add a stylesheet entry for the fontsize for menus
        StyleSheet_Addition_5 = (
            "QMenu::item, QMenu::menuAction, QMenuBar::item, RibbonMenu, RibbonToolButton, RibbonMenu::item, QMenu>QLabel {font-size: "
            + str(Parameters.FONTSIZE_MENUS)
            + "px;}"
        )
        self.StyleSheet = self.StyleSheet + StyleSheet_Addition_5
        self.setStyleSheet(self.StyleSheet)
                
        # add a stylesheet entry for the hover color for menus
        StyleSheet_Addition_6 = (
            "QMenu::item:selected, QMenu::menuAction:selected, QMenuBar::item:selected, QComboBox::item:selected, QListView::item:hover, QListView::item:selected {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
            + ";}"
        )
        self.StyleSheet = self.StyleSheet + StyleSheet_Addition_6
        self.setStyleSheet(self.StyleSheet)
        mw.setStyleSheet(mw.styleSheet() + StyleSheet_Addition_6)
        self.SettingsMenu.setStyleSheet(self.SettingsMenu.styleSheet() + StyleSheet_Addition_6)
            
        stylesheet_tooltip = (
            """QToolTip {
            background-color: #FFFFE1;
            color: black;
            border: black solid 1px;
            border-radius: 2px;
            }""")
        self.SettingsMenu.setStyleSheet(self.SettingsMenu.styleSheet() + stylesheet_tooltip)
        
        # get the state of the mainwindow
        self.MainWindowLoaded = True

        # Set these settings and connections at init
        # Set the autohide behavior of the ribbon
        preferences = App.ParamGet("User parameter:BaseApp/Preferences/DockWindows")
        if preferences.GetBool("ActivateOverlay") is True:
            Parameters.USE_OVERLAY = True
        else:
            Parameters.USE_OVERLAY = False
        if preferences.GetBool("ActivateOverlay") is True or Parameters.USE_OVERLAY is True:
            Parameters.AUTOHIDE_RIBBON = False
        self.setAutoHideRibbon(Parameters.AUTOHIDE_RIBBON)
        
        # Get the parameter group
        OverlayParam_Top = App.ParamGet(
            "User parameter:BaseApp/MainWindow/DockWindows/OverlayTop"
        )
        if Parameters.USE_OVERLAY is False:
            # Parameters.USE_FC_OVERLAY = False
            self.OverlayToggled_Top = False

            # Create a new string without "Ribbon"       
            newString = OverlayParam_Top.GetString("Widgets").replace("Ribbon,", "")
            # Set the new string in parameters
            OverlayParam_Top.SetString("Widgets",newString)
        
        if Parameters.USE_OVERLAY is True:
            self.OverlayToggled_Top = True
            if Parameters.OVERLAYSTATE == 1:
                # Get the current string, if Ribbon is not in it, add it
                newString = OverlayParam_Top.GetString("Widgets")
                if "Ribbon" not in newString:
                    newString = "Ribbon," + newString
                    OverlayParam_Top.SetString("Widgets",newString)
            if Parameters.OVERLAYSTATE == 0:
                self.OverlayToggled_Top = False
                # Create a new string without "Ribbon"       
                newString = OverlayParam_Top.GetString("Widgets").replace("Ribbon,", "")
                # Set the new string in parameters
                OverlayParam_Top.SetString("Widgets",newString)
        App.saveParameter()

        # Remove the collapseble button
        RightToolbar = self.rightToolBar()
        RightToolbar.removeAction(RightToolbar.actions()[0])

        # make sure that the ribbon cannot "disappear"
        self.setMinimumHeight(self.RibbonMinimalHeight)
        self.setSizeIncrement(1, 1)

        # Set the menuBar hidden as standard
        mw.menuBar().hide()
        if self.isEnabled() is False:
            mw.menuBar().show()

        # connect a tabbar click event to the tarbar click funtion
        # this used to replaced the native functions
        self.tabBar().tabBarClicked.connect(self.onTabBarClicked)

        # override the default scroll behavior with a custom function
        self.tabBar().wheelEvent = lambda event_tabBar: self.wheelEvent_TabBar(
            event_tabBar
        )
        self.wheelEvent = lambda event_CC: self.wheelEvent_CC(event_CC)
        self.tabBar().setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.currentCategory().setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # Customize the tabBar. Has only to be done once
        # The scrollbuttons for the ribbon are set per ribbon tab
        # So they are set in self.BuildPanels()
        #
        # Set the scroll buttons on the tabbar
        ScrollLeftButton_Tab: QToolButton = self.tabBar().findChildren(QToolButton)[0]
        ScrollRightButton_Tab: QToolButton = self.tabBar().findChildren(QToolButton)[1]
        # get the icons
        ScrollLeftButton_Tab_Icon = StyleMapping_Ribbon.ReturnStyleItem(
            "ScrollLeftButton_Tab"
        )
        ScrollRightButton_Tab_Icon = StyleMapping_Ribbon.ReturnStyleItem(
            "ScrollRightButton_Tab"
        )
        # Set the icons     
        StyleSheet = (
            """QTabBar::pane {
                margin: 10px;
                } 
                QTabBar QToolButton {
                    height: 24px;
                    margin-top: 6px;
                    margin-bottom: 6px;
                    background: """
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color", True, True)
            + """}
                QTabBar QToolButton:hover {
                    background: """
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover", True, True)
            + """}
                QTabBar QToolButton::left-arrow {
                    image: none;
                }
                QTabBar QToolButton::right-arrow {
                    image: none;
                }"""
            )
        BackgroundColor = StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
        if (
            int(App.Version()[0]) == 0
            and int(App.Version()[1]) <= 21
            and BackgroundColor is not None
        ):
            StyleSheet = (
                """QToolButton {image: none;background: """
                + BackgroundColor
                + """};QToolButton::arrow {image: none;margin-top:6px;margin-bottom:6px;};"""
            )
        if ScrollLeftButton_Tab_Icon is not None:
            ScrollLeftButton_Tab.setStyleSheet(StyleSheet)
            ScrollLeftButton_Tab.setIcon(ScrollLeftButton_Tab_Icon)
            ScrollLeftButton_Tab.setArrowType(Qt.ArrowType.NoArrow)
        else:
            ScrollLeftButton_Tab.setArrowType(Qt.ArrowType.LeftArrow)
        if ScrollRightButton_Tab_Icon is not None:
            ScrollRightButton_Tab.setStyleSheet(StyleSheet)
            ScrollRightButton_Tab.setIcon(ScrollRightButton_Tab_Icon)
            ScrollRightButton_Tab.setArrowType(Qt.ArrowType.NoArrow)
        else:
            ScrollRightButton_Tab.setArrowType(Qt.ArrowType.RightArrow)

        # Remove persistant toolbars
        PersistentToolbars = App.ParamGet(
            "User parameter:Tux/PersistentToolbars/User"
        ).GetGroups()
        for Group in PersistentToolbars:
            Parameter = App.ParamGet(
                "User parameter:Tux/PersistentToolbars/User/" + Group
            )
            Parameter.SetString("Top", "")
            Parameter.SetString("Left", "")
            Parameter.SetString("Right", "")
            Parameter.SetString("Bottom", "")

        # Connect shortcuts
        #
        # Application menu
        ShortcutKey = "Alt+A"
        try:
            CustomShortCuts = App.ParamGet(
                "User parameter:BaseApp/Preferences/Shortcut"
            )
            if "Ribbon_Menu" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Menu") != "":
                ShortcutKey = CustomShortCuts.GetString("Ribbon_Menu")
        except:  # noqa: E722
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
        self.applicationOptionButton().setShortcut(ShortcutKey)
        ToolTip = (
            f"<b>FreeCAD menu</b><br></br>(<i>{ShortcutKey}</i>)"
        )
        self.applicationOptionButton().setToolTip(ToolTip)

        # Add a custom close event to show the original menubar again
        self.closeEvent = lambda close: self.closeEvent(close)
        # Add a custom enter event to the tabbar
        self.tabBar().enterEvent = lambda enter: self.enterEvent_Custom(enter)
        # When hovering over the menu button, hide the ribbon
        self.applicationOptionButton().enterEvent = lambda enter: self.leaveEvent(enter)

        # Rearrange the tabbar and toolbars
        #
        #
        # Create a floating button
        FloatingButton = QToolButton()
        FloatingButton.setObjectName("FloatButton")
        FloatingButton.setFixedSize(QSize(self.iconSize * 0.8,self.iconSize * 0.8))
        FloatingButton.clicked.connect(self.on_DockWidget_Toggled)
        FloatingButton.setIcon(StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[6])
        FloatingButton.setToolTip(translate("FreeCAD Ribbon", "Set the ribbon docked or floating"))
        FloatingButton.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("toolbutton") + "QToolButton {border: none;}")
        FloatingButton.setStyleSheet(FloatingButton.styleSheet() + """\nQToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }"""
                )
        #
        # Create an overlay button  
        overlayButton = QToolButton()
        overlayButton.setFixedSize(QSize(self.iconSize * 0.8,self.iconSize * 0.8))
        overlayButton.setIcon(StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[5])
        overlayButton.setToolTip(translate("FreeCAD Ribbon", "Toggle overlay "))
        overlayButton.setObjectName("overlayButton")
        overlayButton.clicked.connect(self.on_overlayButton_toggled)
        overlayButton.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("toolbutton") + "QToolButton {border: none;}")
        overlayButton.setStyleSheet(overlayButton.styleSheet() + """\nQToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }"""
                )
        if Parameters.USE_OVERLAY is True:
            overlayButton.animateClick() # Otherwise, the first time you need to click twice
        if Parameters.USE_OVERLAY is False:
            overlayButton.setDisabled(True)
            overlayButton.setIcon(QIcon())
            overlayButton.setFixedSize(QSize(0.1,self.iconSize * 0.8))
        
        # Set the ribbon height
        extraOffset = 0
        # if Parameters.HIDE_PANEL_TITLES:
        #     extraOffset = Parameters.FONTSIZE_PANELS           
        if (
            Parameters.TOOLBAR_POSITION == 0
            or Parameters.TOOLBAR_POSITION == 1
        ):
            # Get the widgets
            _quickAccessToolBarWidget = self.quickAccessToolBar()
            _titleLabel = self._titleWidget._titleLabel
            _rightToolBar = self.rightToolBar()
            _tabBar = self.tabBar()
            # Remove the widgets
            self._titleWidget._tabBarLayout.removeWidget(_quickAccessToolBarWidget)
            self._titleWidget._tabBarLayout.removeWidget(_titleLabel)
            self._titleWidget._tabBarLayout.removeWidget(_rightToolBar)
            self._titleWidget._tabBarLayout.removeWidget(_tabBar)
            if Parameters.TOOLBAR_POSITION == 0:  # Toolbars above tabbar
                # Set the font size for the label
                font: QFont = _titleLabel.font()
                font.setPixelSize(Parameters.FONTSIZE_MENUS + 1)
                _titleLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
                _titleLabel.setFont(font)
                # Set the label text to FreeCAD's version
                if Parameters.HIDE_TITLEBAR_FC is True:
                    text = (
                        f"FreeCAD {App.Version()[0]}.{App.Version()[1]}.{App.Version()[2]}"
                    )
                    _titleLabel.setText(text)
                # Create a spacer to set the tab
                spacer = QWidget()
                spacer.setSizePolicy(
                    QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding
                )
                spacer.setFixedWidth(3)
                self._titleWidget._tabBarLayout.setContentsMargins(3, 3, 3, 0)
                self._titleWidget._tabBarLayout.addWidget(
                    _quickAccessToolBarWidget, 0, 0, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )
                self._titleWidget._tabBarLayout.addWidget(
                    _titleLabel, 0, 1, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )
                self._titleWidget._tabBarLayout.addWidget(
                    _rightToolBar, 0, 3, 1, 4, Qt.AlignmentFlag.AlignVCenter
                )
                self._titleWidget._tabBarLayout.addWidget(
                    spacer, 1, 4, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )
                self._titleWidget._tabBarLayout.addWidget(
                    _tabBar, 1, 0, 1, 4, Qt.AlignmentFlag.AlignVCenter
                )
                # self._titleWidget._tabBarLayout.addLayout(
                #     GroupBox, 1, 4, 1, 1, Qt.AlignmentFlag.AlignVCenter
                # )
                self._titleWidget._tabBarLayout.addWidget(
                    overlayButton, 1, 5, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )                
                self._titleWidget._tabBarLayout.addWidget(
                    FloatingButton, 1, 6, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )
                # Change the offsets
                self.RibbonMinimalHeight = self.QuickAccessButtonSize * 2 + 20
                self.RibbonOffset = self.QuickAccessButtonSize + self.TabBar_Size + 27 + Parameters.RIBBON_HEIGHT_OFFSET - extraOffset
                self._titleWidget._tabBarLayout.setRowMinimumHeight(
                    0, self.QuickAccessButtonSize
                )
                self._titleWidget._tabBarLayout.setRowMinimumHeight(1, self.TabBar_Size)
            if Parameters.TOOLBAR_POSITION == 1:  # Toolbars inline with tabbar
                # Add the widgets again in a different position
                self._titleWidget._tabBarLayout.addWidget(
                    _quickAccessToolBarWidget, 0, 0, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )
                self._titleWidget._tabBarLayout.addWidget(
                    _tabBar, 0, 1, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )
                self._titleWidget._tabBarLayout.addWidget(
                    _titleLabel, 0, 2, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )
                # self._titleWidget._tabBarLayout.addLayout(
                #     GroupBox, 0, 3, 1, 1, Qt.AlignmentFlag.AlignVCenter
                # )
                self._titleWidget._tabBarLayout.addWidget(
                    overlayButton, 0, 4, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )                
                self._titleWidget._tabBarLayout.addWidget(
                    FloatingButton, 0, 5, 1, 1, Qt.AlignmentFlag.AlignVCenter
                )
                self._titleWidget._tabBarLayout.addWidget(
                    _rightToolBar, 0, 6, 1, 2, Qt.AlignmentFlag.AlignVCenter
                )
                # Change the offsets
                self.RibbonMinimalHeight = self.QuickAccessButtonSize + 10
                if self.TabBar_Size > self.QuickAccessButtonSize:
                    self.RibbonOffset = 15 + self.TabBar_Size + Parameters.RIBBON_HEIGHT_OFFSET- extraOffset
                else:
                    self.RibbonOffset = 15 + self.QuickAccessButtonSize + Parameters.RIBBON_HEIGHT_OFFSET- extraOffset
                self._titleWidget._tabBarLayout.setRowMinimumHeight(
                    0, self.QuickAccessButtonSize
                )

        # Set the font color
        self._titleWidget.setStyleSheet(f"color: {StyleMapping_Ribbon.ReturnStyleItem('FontColor')}")
                
        # Get the main window, its style, the ribbon and the restore button
        try:
            RestoreButton: QToolButton = self.rightToolBar().findChildren(
                QToolButton, "RestoreButton"
            )[0]
            # If the mainwindow is maximized, set the window state to maximize and set the correct icon
            if mw.isMaximized():
                try:
                    RestoreButton.setIcon(
                        StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[2]
                    )
                except:  # noqa: E722
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            # If the mainwindow is not maximized, set the window state to no state and set the correct icon
            if mw.isMaximized() is False:
                try:
                    RestoreButton.setIcon(
                        StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[1]
                    )
                except:  # noqa: E722
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
        except:  # noqa: E722
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
        # ------------------------------------------------------------------------------------------------------------------     
        
        # Install eventfilters and connect custom events -------------------------------------------------------------------
        #
        # Install an event filter to catch events from the main window and act on it.
        mw.installEventFilter(EventInspector_RibbonUI_1(mw))
        
        # Activate some WB's first to ensure proper loading of the panels
        for Wb in self.WBtoLoadFirst:
            try:
                if Wb in Gui.listWorkbenches():
                    Gui.activateWorkbench(Wb)
                    self.isWbLoaded[Wb] = True
            except:  # noqa: E722
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
        
         # Activate the last used wb 
         # This is needed when buttons from other workbenches are added to a panel
        preferences = App.ParamGet("User parameter:BaseApp/Preferences/General")
        result = preferences.GetString("LastModule")
        try:
            cmd = Gui.Command.get('Std_Workbench')
            actions = cmd.getAction()
            for action in actions:
                if action.objectName() == result:
                    index = action.data()
                    Gui.runCommand('Std_Workbench',index)
        except:  # noqa: E722
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            pass
        
        # This is needed to be able to drag the main window properly when the titlebar is hidden
        self._titleWidget.mousePressEvent = lambda e: self.mousePress_Titlebar(e)
        mw.moveEvent = lambda e: self.mouseMove_Titlebar(e)
        
        if Parameters.BETA_FUNCTIONS_ENABLED is True:
                self.BetaFunctionsEnabled = True   
        else:
            self.BetaFunctionsEnabled = False 

        # Connect a custom moveEvent to the main window. This is needed for the custom titlebar
        mw.moveEvent = lambda e: self.mw_moveEvent(e)
        # ------------------------------------------------------------------------------------------------------------------     
        
        # Create a tabgroup named 'all', if it doesn't exist
        #
        # Create an entry in the dict if there isn't one
        Standard_Functions_Ribbon.add_keys_nested_dict(self.ribbonStructure, ["tabGroups", "All"])
        WorkbenchList = []
        for workbenchName in Gui.listWorkbenches():
            WorkbenchList.append(workbenchName)
        self.ribbonStructure["tabGroups"]["All"] = WorkbenchList
        # Writing to ribbonStructure.json
        JsonFile = Parameters.RIBBON_STRUCTURE_JSON
        with open(JsonFile, "w") as outfile:
            json.dump(self.ribbonStructure, outfile, indent=4) 
        
        # Set the last used tabGroup active
        self._titleWidget.findChild(QComboBox, "GroupBox").setCurrentText(Parameters.CURRENT_TABGROUP)
        self.on_Group_Changed(Parameters.CURRENT_TABGROUP)
        
        # Add a custom context menu to the dockwidgets. With this, the custom toolbar placement functions can be used
        for dockWidget in mw.findChildren(QDockWidget):            
            dockWidget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            dockWidget.customContextMenuRequested.connect(lambda pos: self.contextMenu_Panels_ToolBars(pos))
        
        # Add the same custom context menu to the toolbars. With this, the custom toolbar placement functions can be used
        listToolBars = mw.findChildren(QToolBar)
        for toolbar in listToolBars:
            toolbar.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            toolbar.customContextMenuRequested.connect(lambda pos: self.contextMenu_Panels_ToolBars(pos))        
        
        # ------------------------------------------------------------------------------------------------------------------    
        
        # Load the introduction dialog the first time only           
        if Parameters_Ribbon.Settings.GetBoolSetting("LayoutIntro") is True or Parameters_Ribbon.Settings.GetBoolSetting("LayoutIntro") == None:
            Dialog = LoadLayoutIntroDialog.LoadDialog(mw).form
            Dialog.show()
        else:
            # Set isLoaded to True, to show that the loading is finished
            self.isLoaded = True
            # Fold the ribbon if unpinned
            self.FoldRibbon()
        
        # Make sure that the tooltip has the correct color settings
        styleSheet = self.tabBar().styleSheet()
        self.tabBar().setStyleSheet(styleSheet + """\nQToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }""")
        return

    # region - Custom functions for FreeCAD
    def contextMenu_Panels_ToolBars(self, pos):                                 
        # Create the menu
        menu = StayOpenMenu(mw)
        # Add the dockWidgets
        panel_Names = []
        for dockWidget in mw.findChildren(QDockWidget):
            if dockWidget.objectName() not in self.ExcludedPanels:
                panel_Names.append(dockWidget.objectName())
        panel_Names.sort()
           
        for panel_Name in panel_Names: 
            Action_1 = self.createAction_DockWidget(panel_Name, menu)
            menu.addAction(Action_1)
        # Add a separator
        menu.addSeparator()
        # Add the toolbar actions
        # Get the active workbench and the list of its toolbars  
        workBench = Gui.activeWorkbench()    
        Toolbar_Names = workBench.listToolbars()   
        for Toolbar_Name in Toolbar_Names:
            Action_2 = self.createAction_ToolBar(Toolbar_Name, menu)
            menu.addAction(Action_2)
        
        # Add a separator
        menu.addSeparator()
        
        # Add a lock toolbars action
        LockToolbars_Action = QWidgetAction(menu)     
        LockToolbars_Action.setObjectName("LockToolbars")
        button = QCheckBox()
        button.setObjectName("LockToolbars")
        button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))
        Font = QFont()
        Font.setPixelSize(Parameters.FONTSIZE_MENUS)
        button.setFont(Font)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        button.setText("Lock all toolbars")
        # Check if all toolbars are locked
        button.setChecked(False)
        listToolBars = mw.findChildren(QToolBar)
        Locked = True
        for toolbar in listToolBars:
            if toolbar.isMovable() is False:
                Locked = False
                break
        button.setChecked(not Locked)
        # Connect the checkstate slot
        button.clicked.connect(lambda e: self.LockToolbars(e))
        self.toolbarsLocked = LockToolbars_Action.isChecked()
        # Add the widget to the widget  
        LockToolbars_Action.setDefaultWidget(button)  
        # Add the action
        menu.addAction(LockToolbars_Action)
        
        # Add the customize action for FreeCAD
        cmd = Gui.Command.get("Std_DlgCustomize")
        FC_Customise_Action = cmd.getAction()[0]
        Font = QFont()
        Font.setPixelSize(Parameters.FONTSIZE_MENUS)
        FC_Customise_Action.setFont(Font)
        menu.addAction(FC_Customise_Action)
        
        # create the context menu action
        menu.exec_(QCursor.pos())
        menu.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                    
        return
    # endregion

    # region - Ribbon event fuctions
    
    # Mouse event funtions are needed to allow properly drag the window.
    initialPos = None
    def mousePress_Titlebar(self, event):
        try:
            if self.initialPos is not None:
                self.initialPos = event.pos().toPoint()
        except:  # noqa: E722
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')

    def mouseMove_Titlebar(self, event):
        if self.initialPos is not None:
            delta = event.pos().toPoint() - self.initialPos
            mw.move(
                mw.window().x() + delta.x(),
                mw.window().y() + delta.y(),
            )
            
    def mw_moveEvent(self, event):
        ribbonDock = mw.findChild(QDockWidget, "Ribbon")
        if ribbonDock.isFloating:
            mw.move(mw.pos())
    
    def closeEvent(self, event):
        mw.menuBar().show()
        return True

    def eventFilter(self, obj, event):
        # Disable the standard hover behavior
        if event.type() == QEvent.Type.HoverMove:
            event.ignore()
            return False
        return False

    def enterEvent_Custom(self, QEvent=None):
        # Hide any possible toolbar
        self.hideClassicToolbars()
        TB: QDockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
        TB.show()
                
        # In FreeCAD 1.0, Overlays are introduced. These have also an enterEvent which results in strange behavior
        # Therefore this function is only activated when FreeCAD's overlay function is disabled.
        if (
            Parameters.SHOW_ON_HOVER is True
            and Parameters.USE_OVERLAY is False
        ):
            self.UnfoldRibbon()
            self.setRibbonVisible(True)
        return

    def leaveEvent(self, QEvent):
        if Parameters.AUTOHIDE_RIBBON is True and self.MenuEntered is False:
            self.FoldRibbon()

    # used to scroll a ribbon horizontally, when it's wider than the screen
    def wheelEvent_CC(self, event):
        if self.currentCategory().underMouse():
            x = 0
            # Get the scroll value (1 or -1)
            delta = event.angleDelta().y()
            x += delta and delta // abs(delta)

            NoClicks = Parameters_Ribbon.Settings.GetIntSetting("Ribbon_Scroll")
            if NoClicks == 0 or NoClicks is None:
                NoClicks = 1

            # go back or forward based on x.
            if x == 1:
                for i in range(NoClicks):
                    self.currentCategory().scrollPrevious()
            if x == -1:
                for i in range(NoClicks):
                    self.currentCategory().scrollNext()
        return

    # used to scroll the tabbar horizontally, when it's wider than the screen
    def wheelEvent_TabBar(self, event):
        if self.tabBar().underMouse():
            x = 0
            # Get the scroll value (1 or -1)
            delta = event.angleDelta().y()
            x += delta and delta // abs(delta)

            ScrollButtons_Tab = self.tabBar().children()
            ScrollLeftButton_Tab: QToolButton = ScrollButtons_Tab[0]
            ScrollRightButton_Tab: QToolButton = ScrollButtons_Tab[1]

            NoClicks = Parameters_Ribbon.Settings.GetIntSetting("TabBar_Scroll")
            if NoClicks == 0 or NoClicks is None:
                NoClicks = 1

            # go back or forward based on x.
            if x == 1:
                for i in range(NoClicks):
                    ScrollLeftButton_Tab.click()
            if x == -1:
                for i in range(NoClicks):
                    ScrollRightButton_Tab.click()
        return
    # endregion

    # region - Context event functions
    #            
    def contextMenuEvent(self, event: QContextMenuEvent):
        workbenchName = self.currentCategory().objectName()

        # Create the menu
        self.contextMenu = QMenu(self)
        self.contextMenu.setStyleSheet("spacing: 0px;margin: 0px;padding: 0px;")
        self.contextMenu.setToolTipsVisible(True)
                
        # Get the widget and the panel
        widget = self.childAt(event.pos()).parent()
        panel = widget.parent().parent().parent()     
        separator = widget.findChild(CustomSeparator)
        titleWidget = widget.findChild(RibbonPanelTitle)
        # try to get a quickaccess button or separator if the mouse is over it
        quickaccessbutton = None
        quickaccessseparator = None
        quickaccesstoolbar = None

        if self.quickAccessToolBar().underMouse():
            quickaccesstoolbar = widget
            
            for button in self.quickAccessToolBar().findChildren(QToolButton):
                # Map the for corners of the button to global
                pos_tl = button.mapToGlobal(button.rect().topLeft())
                pos_tr = button.mapToGlobal(button.rect().topRight())
                pos_bl = button.mapToGlobal(button.rect().bottomLeft())
                pos_br = button.mapToGlobal(button.rect().bottomRight())

                # If the position of the context menu event is within the global corners
                # redefine the quickaccess button or control
                if event.globalPos().x() > pos_tl.x() and event.globalPos().x() < pos_tr.x():
                    if event.globalPos().y() > pos_tl.y() and event.globalPos().y() < pos_bl.y():                            
                        if type(button) is QuickAccessToolButton:
                            quickaccessbutton = button
                        if type(button) is QuickAccessSeparator:
                            quickaccessseparator = button
        
        # Add the context menu for the ribbon
        if (
            panel is not None and type(panel) is not RibbonPanel 
            and quickaccessbutton is None 
            and quickaccesstoolbar is None 
            ):                
            # Add a menu to select layout (themes)                
            self.SetLayoutsMenu = self.contextMenu.addMenu(translate("FreeCAD Ribbon", "Layouts"))
            self.SetLayoutsMenu.setToolTipsVisible(True)
            
            # Add a label to indicate the standard layout section
            label = QLabel(translate("FreeCAD Ribbon", "Standard layouts"))
            label.setAlignment(Qt.AlignmentFlag.AlignLeading)
            label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            label.setStyleSheet("QLabel {font-weight: bold; padding: 4px;}")
            label.setObjectName("StandardLayout_Label")
            widget_action = QWidgetAction(self.SetLayoutsMenu)
            widget_action.setDefaultWidget(label)
            self.SetLayoutsMenu.addAction(widget_action)
            self.SetLayoutsMenu.addSeparator()

            # Create a widgetAction with a layout containing two buttons
            Default_Act = QWidgetAction(self.SetLayoutsMenu)
            # Create the first button for activating the layout
            button = QCheckBox()
            if Parameters_Ribbon.Settings.GetStringSetting("Layout") == "Default":
                button.setChecked(True)
            button.setText(translate("FreeCAD Ribbon", "Default"))
            button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))          
            with open(os.path.join(pathLayouts, "Default", "Preferences.json"), "r") as file:
                SettingsFile = json.load(file)
                button.setToolTip(
                f"<b>{translate('FreeCAD Ribbon', 'Default')} </b><br></br>"
                + f"{translate('FreeCAD Ribbon', 'Applies a layout with large, medium and small buttons.')}<br></br>"
                + f"{translate('FreeCAD Ribbon', 'Text is standard enabled for large buttons.')}"
                + f"<p>{translate('FreeCAD Ribbon', 'Button sizes:')}<br></br>"
                + f"&nbsp; {translate('FreeCAD Ribbon', 'Large: ')}{SettingsFile['IconSize_Large']}, {translate('FreeCAD Ribbon', 'medium: ')}{SettingsFile['IconSize_Medium']}, {translate('FreeCAD Ribbon', 'small: ')}{SettingsFile['IconSize_Small']}<br></br>"
                + f"{translate('FreeCAD Ribbon', 'Text sizes:')}<br></br>"
                + f"&nbsp; {translate('FreeCAD Ribbon', 'Menu: ')}{SettingsFile['FontSize_Menus']}, {translate('FreeCAD Ribbon', 'buttons: ')}{SettingsFile['FontSize_Buttons']}, {translate('FreeCAD Ribbon', 'tabs: ')}{SettingsFile['FontSize_Tabs']}, {translate('FreeCAD Ribbon', 'panels: ')}{SettingsFile['FontSize_Panels']}</p>"
                )
            Font = QFont()
            Font.setPixelSize(Parameters.FONTSIZE_MENUS)
            button.setFont(Font)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            button.setObjectName("Default")
            button.clicked.connect(lambda e, x="Default": self.handleLayoutMenuAction(x))
            # Add the widget to the widget action and add the widgetAction to the men
            Default_Act.setDefaultWidget(button)       
            self.SetLayoutsMenu.addAction(Default_Act)
            
            # Create a widgetAction with a layout containing two buttons
            LargeAndMedium_Act = QWidgetAction(self.SetLayoutsMenu)
            # Create the first button for activating the layout
            button = QCheckBox()
            if Parameters_Ribbon.Settings.GetStringSetting("Layout") == "LargeAndMedium":
                button.setChecked(True)
            button.setText(translate("FreeCAD Ribbon", "Large and medium buttons"))
            button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))
            with open(os.path.join(pathLayouts, "LargeAndMedium", "Preferences.json"), "r") as file:
                SettingsFile = json.load(file)
                LargeAndMedium_Act.setToolTip(
                f"<b>{translate('FreeCAD Ribbon', 'Large and medium buttons')} </b><br></br>"
                + f"{translate('FreeCAD Ribbon', 'Applies a layout with large and medium buttons.')}<br></br>"
                + f"{translate('FreeCAD Ribbon', 'Text is standard enabled for large buttons.')}"
                + f"<p>{translate('FreeCAD Ribbon', 'Button sizes:')}<br></br>"
                + f"&nbsp; {translate('FreeCAD Ribbon', 'Large: ')}{SettingsFile['IconSize_Large']}, {translate('FreeCAD Ribbon', 'medium: ')}{SettingsFile['IconSize_Medium']}<br></br>"
                + f"{translate('FreeCAD Ribbon', 'Text sizes:')}<br></br>"
                + f"&nbsp; {translate('FreeCAD Ribbon', 'Menu: ')}{SettingsFile['FontSize_Menus']}, {translate('FreeCAD Ribbon', 'buttons: ')}{SettingsFile['FontSize_Buttons']}, {translate('FreeCAD Ribbon', 'tabs: ')}{SettingsFile['FontSize_Tabs']}, {translate('FreeCAD Ribbon', 'panels: ')}{SettingsFile['FontSize_Panels']}</p>"
                )
            Font = QFont()
            Font.setPixelSize(Parameters.FONTSIZE_MENUS)
            button.setFont(Font)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            button.setObjectName("LargeAndMedium")
            button.clicked.connect(lambda e, x="LargeAndMedium": self.handleLayoutMenuAction(x))
            # Add the widget to the widget action and add the widgetAction to the men
            LargeAndMedium_Act.setDefaultWidget(button)       
            self.SetLayoutsMenu.addAction(LargeAndMedium_Act)
            
             # Create a widgetAction with a layout containing two buttons
            AllSmall_Act = QWidgetAction(self.SetLayoutsMenu)
            # Create the first button for activating the layout
            button = QCheckBox()
            if Parameters_Ribbon.Settings.GetStringSetting("Layout") == "AllSmall":
                button.setChecked(True)
            button.setText(translate("FreeCAD Ribbon", "All small buttons"))
            button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))
            with open(os.path.join(pathLayouts, "AllSmall", "Preferences.json"), "r") as file:
                SettingsFile = json.load(file)
                AllSmall_Act.setToolTip(
                f"<b>{translate('FreeCAD Ribbon', 'All small buttons')} </b><br></br>"
                + f"{translate('FreeCAD Ribbon', 'Applies a layout with only small buttons.')}<br></br>"
                + f"{translate('FreeCAD Ribbon', 'Text is standard disabled.')}"
                + f"<p>{translate('FreeCAD Ribbon', 'Button size: ')}{SettingsFile['IconSize_Small']}<br></br>"
                + f"{translate('FreeCAD Ribbon', 'Text sizes:')}<br></br>"
                + f"&nbsp; {translate('FreeCAD Ribbon', 'Menu: ')}{SettingsFile['FontSize_Menus']}, {translate('FreeCAD Ribbon', 'buttons: ')}{SettingsFile['FontSize_Buttons']}, {translate('FreeCAD Ribbon', 'tabs: ')}{SettingsFile['FontSize_Tabs']}, {translate('FreeCAD Ribbon', 'panels: ')}{SettingsFile['FontSize_Panels']}</p>"
                )
            Font = QFont()
            Font.setPixelSize(Parameters.FONTSIZE_MENUS)
            button.setFont(Font)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            button.setObjectName("AllSmall")
            button.clicked.connect(lambda e, x="AllSmall": self.handleLayoutMenuAction(x))
            # Add the widget to the widget action and add the widgetAction to the men
            AllSmall_Act.setDefaultWidget(button)       
            self.SetLayoutsMenu.addAction(AllSmall_Act)

             # Create a widgetAction with a layout containing two buttons
            AllMedium_Act = QWidgetAction(self.SetLayoutsMenu)
            # Create the first button for activating the layout
            button = QCheckBox()
            if Parameters_Ribbon.Settings.GetStringSetting("Layout") == "AllMedium":
                button.setChecked(True)
            button.setText(translate("FreeCAD Ribbon", "All medium buttons"))
            button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))
            with open(os.path.join(pathLayouts, "AllMedium", "Preferences.json"), "r") as file:
                SettingsFile = json.load(file)
                AllMedium_Act.setToolTip(
                f"<b>{translate('FreeCAD Ribbon', 'All medium buttons')} </b><br></br>"
                + f"{translate('FreeCAD Ribbon', 'Applies a layout with only medium buttons.')}<br></br>"
                + f"{translate('FreeCAD Ribbon', 'Text is standard disabled.')}"
                + f"<p>{translate('FreeCAD Ribbon', 'Button size: ')}{SettingsFile['IconSize_Medium']}<br></br>"
                + f"{translate('FreeCAD Ribbon', 'Text sizes:')}<br></br>"
                + f"&nbsp; {translate('FreeCAD Ribbon', 'Menu: ')}{SettingsFile['FontSize_Menus']}, {translate('FreeCAD Ribbon', 'buttons: ')}{SettingsFile['FontSize_Buttons']}, {translate('FreeCAD Ribbon', 'tabs: ')}{SettingsFile['FontSize_Tabs']}, {translate('FreeCAD Ribbon', 'panels: ')}{SettingsFile['FontSize_Panels']}</p>"
                )
            Font = QFont()
            Font.setPixelSize(Parameters.FONTSIZE_MENUS)
            button.setFont(Font)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            button.setObjectName("AllMedium")
            button.clicked.connect(lambda e, x="AllMedium": self.handleLayoutMenuAction(x))
            # Add the widget to the widget action and add the widgetAction to the men
            AllMedium_Act.setDefaultWidget(button)       
            self.SetLayoutsMenu.addAction(AllMedium_Act)
            
            # Add any user defined layout to the menu
            UserLayoutDir = os.path.join(ConfigDirectory, "UserLayouts")
            userLayouts = []
            if os.path.exists(UserLayoutDir) is True:
                for root, dirs, files in os.walk(UserLayoutDir):
                    for Dir in dirs:
                        if len(dir(Dir)) > 0:
                            userLayouts.append(Dir)
            if len(userLayouts) > 0:
                # Add a label to indicate the user layout section
                self.SetLayoutsMenu.addSeparator().setVisible(False)
                label = QLabel(translate("FreeCAD Ribbon", "User layouts"))
                label.setAlignment(Qt.AlignmentFlag.AlignLeading)
                label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
                label.setStyleSheet("QLabel {font-weight: bold; padding: 4px;}")
                label.setObjectName("StandardLayout_Label")
                widget_action = QWidgetAction(self.SetLayoutsMenu)
                widget_action.setDefaultWidget(label)
                self.SetLayoutsMenu.addAction(widget_action)
                self.SetLayoutsMenu.addSeparator()
                
                for layout in userLayouts:
                    # Create a widgetAction with a layout containing two buttons
                    widget_action = QWidgetAction(self.SetLayoutsMenu)
                    buttonLayout = QHBoxLayout()
                    # Create the first button for activating the layout
                    button = QCheckBox()
                    if Parameters_Ribbon.Settings.GetStringSetting("Layout") == layout:
                        button.setChecked(True)
                    button.setText(translate("FreeCAD Ribbon", layout))
                    button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))
                    with open(os.path.join(UserLayoutDir, layout, "Preferences.json"), "r") as file:
                        SettingsFile = json.load(file)
                        button.setToolTip(
                            f"<b>{layout}</b>"
                            + f"<p>{translate('FreeCAD Ribbon', 'Button sizes:')}<br></br>"
                            + f"&nbsp; {translate('FreeCAD Ribbon', 'Large: ')}{SettingsFile['IconSize_Large']}, {translate('FreeCAD Ribbon', 'medium: ')}{SettingsFile['IconSize_Medium']}, {translate('FreeCAD Ribbon', 'small: ')}{SettingsFile['IconSize_Small']}<br></br>"
                            + f"{translate('FreeCAD Ribbon', 'Text sizes:')}<br></br>"
                            + f"&nbsp; {translate('FreeCAD Ribbon', 'Menu: ')}{SettingsFile['FontSize_Menus']}, {translate('FreeCAD Ribbon', 'buttons: ')}{SettingsFile['FontSize_Buttons']}, {translate('FreeCAD Ribbon', 'tabs: ')}{SettingsFile['FontSize_Tabs']}, {translate('FreeCAD Ribbon', 'panels: ')}{SettingsFile['FontSize_Panels']}</p>"
                            )
                    Font = QFont()
                    Font.setPixelSize(Parameters.FONTSIZE_MENUS)
                    button.setFont(Font)
                    button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
                    button.setObjectName(layout)
                    button.clicked.connect(lambda e, x=layout: self.handleLayoutMenuAction(x))
                    # Create a delete button
                    deleteButton = QToolButton()
                    deleteButton.setObjectName(f"del_{layout}")
                    deleteButton.setStyleSheet(deleteButton.styleSheet()
                        + "QToolButton { border: none;padding: 3px} "
                        + "QToolButton:hover { border: 0.5px solid "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-radius: 0px;}"
                        + """\nQToolTip {
                        background-color: #FFFFE1;
                        color: black;
                        border: black solid 1px;
                        border-radius: 2px;
                        }"""
                    )
                    deleteButton.setToolTip(f"{translate('FreeCAD Ribbon', 'Delete user layout')} '{layout}'")
                    pixmap = QPixmap(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons", "edit_Cancel.svg"))
                    icon = QIcon(pixmap)
                    deleteButton.setIcon(icon)
                    deleteButton.clicked.connect(lambda e, x=layout: self.RemoveUserLayout(x))
                    # Add the two buttons to the layout
                    buttonLayout.addWidget(button)
                    buttonLayout.addWidget(deleteButton)
                    buttonLayout.setContentsMargins(0,0,0,0)
                    # Create a widget to set the layout on
                    widget = QWidget()
                    widget.setLayout(buttonLayout)
                    widget.setStyleSheet("background-color: none")
                    # Add the widget to the widget action and add the widgetAction to the men
                    widget_action.setDefaultWidget(widget)                  
                    self.SetLayoutsMenu.addAction(widget_action)


            # Add a separator
            self.contextMenu.addSeparator()

            # Add a menu to select tabs to be shown
            menu = StayOpenMenu(self.contextMenu)
            menu.setObjectName("TabsMenu")
            GroupName: QComboBox = self._titleWidget.findChild(QComboBox, "GroupBox").currentText()                
            for i in range(self.tabBar().count()):
                WorkbenchName = self.tabBar().tabData(i)
                if "tabGroups" in self.ribbonStructure and GroupName in self.ribbonStructure["tabGroups"] and GroupName != "All":
                    if WorkbenchName != "NoneWorkbench" and WorkbenchName in self.ribbonStructure["tabGroups"][GroupName]:
                        if WorkbenchName != "NoneWorkbench":
                            menu.addAction(self.createAction_Tabs(WorkbenchName, menu))
                elif "tabGroups" not in self.ribbonStructure and WorkbenchName != "NoneWorkbench":
                    menu.addAction(self.createAction_Tabs(WorkbenchName, menu))
                else:
                    menu.addAction(self.createAction_Tabs(WorkbenchName, menu))
            SetTabAct = self.contextMenu.addMenu(menu)
            SetTabAct.setText(translate("FreeCAD Ribbon", "Tabs"))
            
            # Add a menu to select toolbars to be shown
            #
            # Store the toolbar names
            workBench = Gui.activeWorkbench()
            Toolbar_Names = workBench.listToolbars()
            # Fill the toolbar menu with actions                     
            menu = StayOpenMenu(mw)
            for Toolbar_Name in Toolbar_Names:
                Action = self.createAction_ToolBar(Toolbar_Name, menu)
                menu.addAction(Action)
            SetToolbarAct = self.contextMenu.addMenu(menu)
            SetToolbarAct.setText(translate("FreeCAD Ribbon", "Toolbars"))
            
            # Add a menu to select panels to be shown
            #
            # Get the active workbench
            workBench = Gui.activeWorkbench()
            # Store the panel names
            panel_Names = []
            for dockWidget in  mw.findChildren(QDockWidget):
                if dockWidget.objectName() not in self.ExcludedPanels:
                    panel_Names.append(dockWidget.objectName())
            panel_Names.sort()   
            menu = StayOpenMenu(mw)
            for Panel_Name in panel_Names:
                Action = self.createAction_DockWidget(Panel_Name, menu)
                menu.addAction(Action)
            SetPanelAct = self.contextMenu.addMenu(menu)
            SetPanelAct.setText(translate("FreeCAD Ribbon", "Panels"))

        # Add Customize buttons for entering and exiting customize enviroment
        self.contextMenu.addSeparator()
        title = translate("FreeCAD Ribbon", "Customize")
        # If betaFunctions is enabled, Add more
        if self.BetaFunctionsEnabled is True:                            
            # Check if the panel is not none and of type RibbonPanel. If so, continue
            if panel is not None and type(panel) is RibbonPanel:  # noqa: SIM102
                if ((type(widget) is QToolButton or type(widget) is RibbonPanelItemWidget) and self.CustomizeEnabled is True and titleWidget is None):  # noqa: SIM102
                    self.contextMenu.clear()
                    if separator is None:
                        # Define the context menu for buttons
                        self.contextMenu.setContentsMargins(0,0,0,0)
                        self.contextMenu.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
    
                        # Check if the widget has text enabled
                        textVisible = None
                        try:
                            CommandName = ""
                            for child in widget.children():
                                if (type(child) is QToolButton and child.objectName() == "CommandButton"):
                                    CommandName = child.objectName()
                            textVisible = self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["commands"][CommandName]["textEnabled"]
                        except:  # noqa: E722
                            if Parameters.DEBUG_MODE:
                                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                        if textVisible is None:
                            for child in widget.children():
                                if type(child) is QLabel:
                                    textVisible = child.isVisible()
                        if textVisible is None:
                            textVisible = False                                    
                        # set the checkbox for enabling text
                        RibbonButtonAction_Text = ToggleAction(self, translate("FreeCAD Ribbon", "Show button text"), "Top", Parameters.FONTSIZE_MENUS)
                        RibbonButtonAction_Text.setObjectName("ShowButtonText")
                        RibbonButtonAction_Text.setChecked(textVisible)
                        RibbonButtonAction_Text.setText(translate("FreeCAD Ribbon", "Show button text"))
                        StyleSheet = ("""
                            background-color: none;
                            margin: 0px;
                            spacing: 0px;
                            """
                        )
                        RibbonButtonAction_Text.setStyleSheet(StyleSheet)
                        # Set the checkbox action checked or unchecked
                        RibbonButtonAction_Text.setChecked(textVisible)
                        if textVisible is True:
                            RibbonButtonAction_Text.setCheckState(Qt.CheckState.Checked)
                        if textVisible is False:
                            RibbonButtonAction_Text.setCheckState(Qt.CheckState.Unchecked)
                        RibbonButtonAction_Text.setFixedSize(50,30)                        
                        RibbonButtonAction_Text.checkStateChanged.connect(lambda: self.on_TextState_Changed(panel, widget, RibbonButtonAction_Text.isChecked()))
                        # Add the checkbox action to the contextmenu
                        self.contextMenu.addAction(RibbonButtonAction_Text)
                        
                        # Set the dropdown for the button style
                        RibbonButtonAction_Style = ComboBoxAction(self, translate("FreeCAD Ribbon", "Set button type"), "Top", Parameters.FONTSIZE_MENUS)
                        RibbonButtonAction_Style.combobox.clear()
                        RibbonButtonAction_Style.combobox.addItem("Small")
                        RibbonButtonAction_Style.combobox.addItem("Medium")
                        RibbonButtonAction_Style.combobox.addItem("Large")
                        RibbonButtonAction_Style.setObjectName("ButtonStyle")
                        StyleSheet = ("""QLabel {
                                background-color: none;
                                margin: 0px;
                                spacing: 0px;
                            }               
                            QComboBox {
                                padding-left: 6px;
                            }             
                            QComboBox QAbstractItemView {
                                background-color: none
                            }
                            """
                        )
                        RibbonButtonAction_Style.setStyleSheet(mw.styleSheet() + StyleSheet)
                        if widget.parent().ButtonStyle == RibbonButtonStyle.Small:
                            RibbonButtonAction_Style.setCurrentText("Small")
                        if widget.parent().ButtonStyle == RibbonButtonStyle.Medium:
                            RibbonButtonAction_Style.setCurrentText("Medium")
                        if widget.parent().ButtonStyle == RibbonButtonStyle.Large:
                            RibbonButtonAction_Style.setCurrentText("Large")
                        RibbonButtonAction_Style.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
                        RibbonButtonAction_Style.currentTextChanged.connect(lambda: self.on_ButtonStyle_Clicked(panel, widget, RibbonButtonAction_Style))                      
                        self.contextMenu.addAction(RibbonButtonAction_Style)
                        
                        # Add a line edit for changing the text
                        ChangeButtonText = LineEditAction(self, translate("FreeCAD Ribbon", "Set button text"), Parameters.FONTSIZE_MENUS)
                        ChangeButtonText.setFixedSize(200,21)
                        ChangeButtonText.setClearButtonEnabled(False)  
                        
                        if widget.parent().ButtonStyle != RibbonButtonStyle.Small:
                            ChangeButtonText = PlainTextEditAction(self, translate("FreeCAD Ribbon", "Set button text"), Parameters.FONTSIZE_MENUS)
                            width = (Parameters.FONTSIZE_BUTTONS/widget.font().pointSize())*widget.width() + 10
                            ChangeButtonText.setFixedSize(width,42)
                            ChangeButtonText.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
                        StyleSheet_Text = (
                            """background: """
                            + "white;"
                            + "color: black;"
                            # + f"font-size: {Parameters.FONTSIZE_BUTTONS}px"
                            + """;"""
                        )
                        ChangeButtonText.setStyleSheet_Text(StyleSheet_Text)
                        StyleSheet = ("""
                            background-color: none;
                            margin: 0px;
                            spacing: 0px;
                            """
                        )
                        ChangeButtonText.setStyleSheet(StyleSheet)
                        ChangeButtonText.setObjectName("SetButtonText")                        
                        ChangeButtonText.setText("")
                        text = ""
                        label = widget.parent().findChild(QLabel)
                        if label is not None:
                            text = label.text().replace("\n", " ")
                        ChangeButtonText.setPlaceholderText(text)                        
                        ChangeButtonText.textChanged.connect(lambda: self.on_ButtonLabel_Changing(panel=panel, ButtonWidget=widget, widgetAction=ChangeButtonText))
                        self.contextMenu.addAction(ChangeButtonText)
                        
                        # Create the buttons for adding a separator
                        AddSeparator_Left = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Add separator left"))
                        AddSeparator_Left.triggered.connect(lambda: self.on_AddSeparator_Clicked(panel, widget,"left"))
                        AddSeparator_Right = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Add separator right"))
                        AddSeparator_Right.triggered.connect(lambda: self.on_AddSeparator_Clicked(panel, widget,"right"))                        

                        # create the context menu action
                        self.contextMenu.exec_(self.mapFromGlobal(event.globalPos()))

                        # Disconnect the widgetActions
                        RibbonButtonAction_Style.currentTextChanged.disconnect()
                        RibbonButtonAction_Text.checkStateChanged.disconnect()
                        AddSeparator_Left.triggered.disconnect()                                
                        AddSeparator_Right.triggered.disconnect()
                        ChangeButtonText.textChanged.disconnect()                            
                        # ChangeButtonText.editingFinished.disconnect()

                        widget = None
                        panel = None
                        self.CancelClicked.clear()
                        self.OkClicked.clear()
                        self.contextMenu = None
                        return

            # Create a context menu to change a panel title
            if titleWidget is not None and self.CustomizeEnabled is True and titleWidget.underMouse():
                self.contextMenu.clear()
                panel = titleWidget.parent().parent()
                ChangePanelTitle = LineEditAction(self, translate("FreeCAD Ribbon", "Change panel title"))
                ChangePanelTitle.setObjectName("SetPanelTitle")
                StyleSheet_Text = (
                    """background: """
                    + "white;"
                    + "color: black"
                    + """;"""
                )
                ChangePanelTitle.setStyleSheet_Text(StyleSheet_Text)
                ChangePanelTitle.setText("")
                ChangePanelTitle.setPlaceholderText(panel.title())
                ChangePanelTitle.setClearButtonEnabled(True)
                ChangePanelTitle.textChanged.connect(lambda e: self.on_PanelTitle_Changing(e, panel, ChangePanelTitle))
                ChangePanelTitle.editingFinished.connect(lambda: self.contextMenu.close())
                self.contextMenu.addAction(ChangePanelTitle)
                
                # create the context menu action
                self.contextMenu.exec_(event.globalPos())
                
                # Disconnect the widgetActions
                ChangePanelTitle.textChanged.disconnect()
                ChangePanelTitle.editingFinished.disconnect()
                
                widget = None
                panel = None
                self.CancelClicked.clear()
                self.OkClicked.clear()
                self.contextMenu = None
                return
                    
            # if the separator is not none, its class is correct and it is under the mouse cursor,
            # Create a menu with an remove button
            if separator is not None and type(separator) is CustomSeparator and separator.underMouse():
                if self.CustomizeEnabled is True:
                    panel = separator.parent().parent()
                    # Create the menu
                    RemoveSeparator = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Remove separator"))
                    # create the context menu action
                    RemoveSeparator.triggered.connect(lambda: self.on_RemoveSeparator_Clicked(panel, separator))
                    
                    # create the context menu action
                    self.contextMenu.exec_(event.globalPos())
                    
                    widget = None
                    panel = None
                    self.CancelClicked.clear()
                    self.OkClicked.clear()
                    self.contextMenu = None
                    return
                
            if self.CustomizeEnabled is True:
                # Set the tabs movable
                self.tabBar().setMovable(True)
                
                # Add a context menu to the quickaccess button
                if panel is not None and type(panel) is not RibbonPanel and quickaccessbutton is not None and self.CustomizeEnabled is True:
                    self.contextMenu.clear()
                    # Create the buttons for adding a separator
                    AddSeparator_Left = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Add separator left"))
                    AddSeparator_Left.triggered.connect(lambda: self.on_AddSeparator_QC_Clicked(quickaccessbutton, "left"))
                    AddSeparator_Right = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Add separator right"))
                    AddSeparator_Right.triggered.connect(lambda: self.on_AddSeparator_QC_Clicked(quickaccessbutton,"right"))
                    
                    # Create a button to clear the entire quickaccess toolbar
                    self.contextMenu.addSeparator()
                    clearToolBar = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Clear toolbar"))
                    clearToolBar.triggered.connect(self.on_ClearToolBar_QC_Clicked)
                    
                    # # create the context menu action
                    self.contextMenu.exec_(event.globalPos())
                    
                    # Disconnect the widgetActions
                    AddSeparator_Left.triggered.disconnect()                                
                    AddSeparator_Right.triggered.disconnect()
                    clearToolBar.triggered.disconnect()
                    
                    widget = None
                    panel = None
                    self.CancelClicked.clear()
                    self.OkClicked.clear()
                    self.contextMenu = None
                    return
                    
                if panel is not None and type(panel) is not RibbonPanel and quickaccessseparator is not None and self.CustomizeEnabled is True:
                    self.contextMenu.clear()
                    # Create the buttons for removing the separator
                    removeSeparator = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Remove separator"))
                    removeSeparator.triggered.connect(lambda: self.on_RemoveSeparator_QC_Clicked(quickaccessseparator))
                    
                    # Create a button to clear the entire quickaccess toolbar
                    self.contextMenu.addSeparator()
                    clearToolBar = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Clear toolbar"))
                    clearToolBar.triggered.connect(self.on_ClearToolBar_QC_Clicked)
                    
                    # create the context menu action
                    self.contextMenu.exec_(event.globalPos())
                    
                    # Disconnect the widgetActions
                    removeSeparator.triggered.disconnect()
                    clearToolBar.triggered.disconnect()
                    
                    widget = None
                    panel = None
                    self.CancelClicked.clear()
                    self.OkClicked.clear()
                    self.contextMenu = None
                    return
                
                setUserLayout = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Save current layout"))
                setUserLayout.triggered.connect(lambda: self.AddUserLayout())
                
                # Add a separator
                self.contextMenu.addSeparator()
                # Add a menu for exporting layouts
                ExportLayoutsMenu = self.contextMenu.addMenu(translate("FreeCAD Ribbon", "Export..."))
                ExportLayoutsMenu.setToolTipsVisible(True)
                ExportAll = ExportLayoutsMenu.addAction(translate("FreeCAD Ribbon", "Export layout for all tabs"))
                ExportAll.setToolTip(translate("FreeCAD Ribbon", "Export the complete structure including all tabs"))
                ExportAll.triggered.connect(lambda: self.ExportLayout())
                #
                ExportAll_SeparateFiles = ExportLayoutsMenu.addAction(translate("FreeCAD Ribbon", "Export layout for all tabs in separate files"))
                ExportAll_SeparateFiles.setToolTip(translate("FreeCAD Ribbon", "Export a separate layout file for each tab"))
                ExportAll_SeparateFiles.triggered.connect(lambda: self.ExportLayout("All_SeparateFiles"))
                #
                ExportSingle = ExportLayoutsMenu.addAction(translate("FreeCAD Ribbon", "Export layout for current tab"))
                ExportSingle.setToolTip(translate("FreeCAD Ribbon", "Export the layout from the current tab to a file"))
                ExportSingle.triggered.connect(lambda: self.ExportLayout(self.currentCategory().objectName()))

                # Add a menu for importing a layout
                ImportLayoutsMenu = self.contextMenu.addMenu(translate("FreeCAD Ribbon", "Import..."))
                ImportLayoutsMenu.setToolTipsVisible(True)
                ImportAll = ImportLayoutsMenu.addAction(translate("FreeCAD Ribbon", "Import a layout for all tabs"))
                ImportAll.setToolTip(translate("FreeCAD Ribbon", "Import a layout for all tabs. (Restart required)"))
                ImportAll.triggered.connect(self.ImportLayout)
                #
                ImportSingle = ImportLayoutsMenu.addAction(translate("FreeCAD Ribbon", "Import a layout for current tab"))
                ImportSingle.setToolTip(translate("FreeCAD Ribbon", "Import a layout for the current tab. (Restart required)"))
                ImportSingle.triggered.connect(self.ImportLayout_WorkBench)
                
                # Add a button to restore a layout
                RestoreLayoutAct = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Restore a Ribbon layout"))
                RestoreLayoutAct.setToolTip(translate("FreeCAD Ribbon", "Import a layout from the backup folder. (Restart required)"))
                RestoreLayoutAct.triggered.connect(self.RestoreJson)
                
                # Add a separator
                self.contextMenu.addSeparator()
                title = translate("FreeCAD Ribbon", "Save and exit")
            CustomizeStartAct = self.contextMenu.addAction(title)
            CustomizeStartAct.setIcon(Gui.getIcon("applications-accessories"))
            if self.BetaFunctionsEnabled:
                CustomizeStartAct.triggered.connect(lambda: self.handleContextMenuAction("Start"))            
            if self.CustomizeEnabled is False:
                ShortcutKey = "Alt+L"
                try:
                    CustomShortCuts = App.ParamGet(
                        "User parameter:BaseApp/Preferences/Shortcut"
                    )
                    if "Ribbon_Layout" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Layout") != "":
                        ShortcutKey = CustomShortCuts.GetString("Ribbon_Layout")
                except Exception:
                    pass
                if ShortcutKey != "" and ShortcutKey is not None:
                    CustomizeStartAct.setShortcut(ShortcutKey)
                    self.LayoutMenuShortCut = ShortcutKey        
                
            # Add a cancel button
            CustomizeCancelAct = QAction()                 
            CustomizeCancelAct = self.contextMenu.addAction(translate("FreeCAD Ribbon", "Cancel"))
            def CloseDialog(Dialog):
                if Dialog is not None: 
                    Dialog.close()
                    
            CustomizeCancelAct.triggered.connect(lambda e, x=self.AddCommandsDialog: CloseDialog(x))
            CustomizeCancelAct.setVisible(self.CustomizeEnabled)
                            
            # create the context menu action
            self.contextMenu.exec_(event.globalPos())
            
            CustomizeStartAct.triggered.disconnect()
            CustomizeCancelAct.triggered.disconnect()                        
        else:
            CustomizeStartAct = self.contextMenu.addAction(title)
            CustomizeStartAct.setIcon(Gui.getIcon("applications-accessories"))
            CustomizeStartAct.triggered.connect(self.loadDesignMenu)            
            # create the context menu action
            self.contextMenu.exec_(event.globalPos())  
            return
               
        widget = None
        panel = None
        self.CancelClicked.clear()
        self.OkClicked.clear()
        self.contextMenu = None
        return
    
    def handleLayoutMenuAction(self, LayoutName = "Default"):
        with QScopedCursorOverride():   
            # Define a dict to temporaly store the new layout
            WorkbenchDict = {}
            GeneralDict = {}
            # Add the "workbenches key" to the Workbench Dict
            StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["workbenches"], endEmpty=True)
            # Define a variable for the layout directory 
            LayoutDir = ""
            DefaultSize = "small"
            FirstCommandSize = "large"

            # Set the default layout
            if LayoutName == "Default":
                # Write the layout to the parameters
                Parameters_Ribbon.Settings.SetStringSetting("Layout", "Default")
                # Get the directory with the files for the default layout
                LayoutDir = os.path.join(pathLayouts, "Default")
                # Set the values for the icon sizes
                DefaultSize = "small"
                FirstCommandSize = "large"
                
                SettingsFile = {}
                with open(os.path.join(pathLayouts, "Default", "Preferences.json"), "r") as file:
                    SettingsFile = json.load(file)
                    for key, value in SettingsFile.items():
                        if type(value) is int:
                            Parameters_Ribbon.Settings.SetIntSetting(key, value)
                        if type(value) is bool:
                            Parameters_Ribbon.Settings.SetBoolSetting(key, value)
                        
            elif LayoutName == "LargeAndMedium":
                # Write the layout to the parameters
                Parameters_Ribbon.Settings.SetStringSetting("Layout", "LargeAndMedium")
                # Get the directory with the files for the default layout
                LayoutDir = os.path.join(pathLayouts, "LargeAndMedium")
                # Set the values for the icon sizes
                DefaultSize = "medium"
                FirstCommandSize = "large"
                
                SettingsFile = {}
                with open(os.path.join(pathLayouts, "LargeAndMedium", "Preferences.json"), "r") as file:
                    SettingsFile = json.load(file)
                    for key, value in SettingsFile.items():
                        if type(value) is int:
                            Parameters_Ribbon.Settings.SetIntSetting(key, value)
                        if type(value) is bool:
                            Parameters_Ribbon.Settings.SetBoolSetting(key, value)
                        
            elif LayoutName == "AllSmall":
                # Write the layout to the parameters
                Parameters_Ribbon.Settings.SetStringSetting("Layout", "AllSmall")
                # Get the directory with the files for the default layout
                LayoutDir = os.path.join(pathLayouts, "AllSmall")
                # Set the values for the icon sizes
                DefaultSize = "small"
                FirstCommandSize = "small"
                
                SettingsFile = {}
                with open(os.path.join(pathLayouts, "AllSmall", "Preferences.json"), "r") as file:
                    SettingsFile = json.load(file)
                    for key, value in SettingsFile.items():
                        if type(value) is int:
                            Parameters_Ribbon.Settings.SetIntSetting(key, value)
                        if type(value) is bool:
                            Parameters_Ribbon.Settings.SetBoolSetting(key, value)
                        
            elif LayoutName == "AllMedium":
                # Write the layout to the parameters
                Parameters_Ribbon.Settings.SetStringSetting("Layout", "AllMedium")
                # Get the directory with the files for the default layout
                LayoutDir = os.path.join(pathLayouts, "AllMedium")
                # Set the values for the icon sizes
                DefaultSize = "medium"
                FirstCommandSize = "medium"
                
                SettingsFile = {}
                with open(os.path.join(pathLayouts, "AllMedium", "Preferences.json"), "r") as file:
                    SettingsFile = json.load(file)
                    for key, value in SettingsFile.items():
                        if type(value) is int:
                            Parameters_Ribbon.Settings.SetIntSetting(key, value)
                        if type(value) is bool:
                            Parameters_Ribbon.Settings.SetBoolSetting(key, value)
                        
            else:
                if LayoutName != "":
                    # Write the layout to the parameters
                    Parameters_Ribbon.Settings.SetStringSetting("Layout", LayoutName)
                    # Get the directory with the files for the default layout                
                    LayoutDir = os.path.join(ConfigDirectory, "UserLayouts", LayoutName)
                    
                    SettingsFile = {}
                    with open(os.path.join(ConfigDirectory, "UserLayouts",  LayoutName, "Preferences.json"), "r") as file:
                        SettingsFile = json.load(file)
                        for key, value in SettingsFile.items():
                            if type(value) is int:
                                Parameters_Ribbon.Settings.SetIntSetting(key, value)
                            if type(value) is bool:
                                Parameters_Ribbon.Settings.SetBoolSetting(key, value)

            # Go through the directory     
            for root, dirs, files in os.walk(LayoutDir):
                for filename in files:
                    # Open the file and store its contents in the workbenchdict
                    with open(os.path.join(LayoutDir, filename), "r") as file:
                        try:
                            loadedDict = {}
                            loadedDict.update(json.load(file))
                            
                            if "general" not in filename.lower():
                                # Get the workbench name and add it to the Workbench dict
                                WorkBenchTitle = filename.replace(".json", "")                            
                                if "workbenches" in loadedDict and WorkBenchTitle in loadedDict["workbenches"]:
                                    WorkbenchDict["workbenches"][WorkBenchTitle] = loadedDict["workbenches"][WorkBenchTitle]
                                if "customToolbars" in loadedDict:
                                    StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["customToolbars", WorkBenchTitle], endEmpty=True)
                                    WorkbenchDict["customToolbars"][WorkBenchTitle].update(loadedDict["customToolbars"][WorkBenchTitle])
                                if "newPanels" in loadedDict:
                                    StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["newPanels", WorkBenchTitle], endEmpty=True)
                                    WorkbenchDict["newPanels"][WorkBenchTitle].update(loadedDict["newPanels"][WorkBenchTitle])
                                if "dropdownButtons" in loadedDict:
                                    StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["dropdownButtons"], endEmpty=True)
                                    WorkbenchDict["dropdownButtons"].update(loadedDict["dropdownButtons"])
                            if "general" in filename.lower(): 
                                # Add the list with ignored toolbars
                                if "ignoredWorkbenches" in loadedDict:
                                    Standard_Functions_Ribbon.add_keys_nested_dict(GeneralDict, ["ignoredWorkbenches"], default=[])
                                    GeneralDict["ignoredWorkbenches"] = loadedDict["ignoredWorkbenches"]    
                                # Add the list with ignored toolbars
                                if "ignoredToolbars" in loadedDict:
                                    Standard_Functions_Ribbon.add_keys_nested_dict(GeneralDict, ["ignoredToolbars"], default=[])
                                    GeneralDict["ignoredToolbars"] = loadedDict["ignoredToolbars"]
                                # Add the list with icon only toolbars
                                if "iconOnlyToolbars" in loadedDict:
                                    Standard_Functions_Ribbon.add_keys_nested_dict(GeneralDict, ["iconOnlyToolbars"], default=[])
                                    GeneralDict["iconOnlyToolbars"] = loadedDict["iconOnlyToolbars"]
                                # Add the list with the quickaccess commands
                                if "quickAccessCommands" in loadedDict:
                                    Standard_Functions_Ribbon.add_keys_nested_dict(GeneralDict, ["quickAccessCommands"], default=[])
                                    GeneralDict["quickAccessCommands"] = loadedDict["quickAccessCommands"]
                                if "tabGroups" in loadedDict:
                                    # Add the dict with the tabgroups
                                    Standard_Functions_Ribbon.add_keys_nested_dict(GeneralDict, ["tabGroups"], endEmpty=True)
                                    GeneralDict["tabGroups"] = loadedDict["tabGroups"]
                                if "newPanels" in loadedDict:
                                    StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["newPanels", "Global"], endEmpty=True)
                                    WorkbenchDict["newPanels"]["Global"].update(loadedDict["newPanels"]["Global"])
                        except:
                            if Parameters.DEBUG_MODE is True: 
                                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            
            # Go through all the installed workbenches
            for WorkBenchTitle, Workbench in Gui.listWorkbenches().items():
                if WorkBenchTitle == "NoneWorkbench":
                    continue
                for root, dirs, files in os.walk(LayoutDir):
                    # If the workbench is not in the layout directory, recreate its dict 
                    # with every first command of a toolbar to set to large
                    if WorkBenchTitle + ".json" not in files:  # noqa: SIM102
                        # Activate the workbench
                        Gui.activateWorkbench(WorkBenchTitle)
                        # Get the toolbar with its command
                        ToolBarItems: dict = Workbench.getToolbarItems()
                        # Define a list for the toolbar order
                        ToolBarOrder = []
                        
                        for toolbar, commands in ToolBarItems.items():
                            # Skip certain toolbars
                            if toolbar == "View" or toolbar == "Tools":
                                continue
                            
                            # Create the workbench dict for the order key and set the order bast on the toolbar items
                            StandardFunctions.add_keys_nested_dict(WorkbenchDict,["workbenches",WorkBenchTitle, "toolbars", toolbar, "order"], endEmpty=True)
                            WorkbenchDict["workbenches"][WorkBenchTitle]["toolbars"][toolbar]["order"] = commands
                                                    
                            # Go through the commands
                            for command in commands:
                                # The default size is 'small', if it is the first command, set it to 'large'
                                size = DefaultSize
                                if command == commands[0] and toolbar != "Structure":
                                    size = FirstCommandSize
                                # Create the workbench dict for the command and set the order bast on the toolbar items
                                StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["workbenches", WorkBenchTitle, "toolbars", toolbar, "commands", command, "size"], endEmpty=True)
                                WorkbenchDict["workbenches"][WorkBenchTitle]["toolbars"][toolbar]["commands"][command]["size"] = size
                            # Add the toolbar to the toolbar order list
                            ToolBarOrder.append(toolbar)
                        # Write the toolbar order to the workbench dict
                        WorkbenchDict["workbenches"][WorkBenchTitle]["toolbars"]["order"] = ToolBarOrder
            
            # Update the ribbonStructure dict with the temporary WorkbenchDict
            if "workbenches" in self.ribbonStructure and "workbenches" in WorkbenchDict:
                self.ribbonStructure["workbenches"] = WorkbenchDict["workbenches"]
            if "customToolbars" in self.ribbonStructure and "customToolbars" in WorkbenchDict:
                self.ribbonStructure["customToolbars"] = WorkbenchDict["customToolbars"]
            if "newPanels" in self.ribbonStructure and "newPanels" in WorkbenchDict:
                self.ribbonStructure["newPanels"] = WorkbenchDict["newPanels"]
            if "dropdownButtons" in self.ribbonStructure and "dropdownButtons" in WorkbenchDict:
                self.ribbonStructure["dropdownButtons"] = WorkbenchDict["dropdownButtons"]
            
            # Update the ribbonStructure dict with the temporary GeneralDict
            if "ignoredWorkbenches" in self.ribbonStructure and "ignoredWorkbenches" in GeneralDict:
                self.ribbonStructure["ignoredWorkbenches"] = GeneralDict["ignoredWorkbenches"]
            if "ignoredToolbars" in self.ribbonStructure and "ignoredToolbars" in GeneralDict:
                self.ribbonStructure["ignoredToolbars"] = GeneralDict["ignoredToolbars"]
            if "iconOnlyToolbars" in self.ribbonStructure and "iconOnlyToolbars" in GeneralDict:
                self.ribbonStructure["iconOnlyToolbars"] = GeneralDict["iconOnlyToolbars"]
            if "quickAccessCommands" in self.ribbonStructure and "quickAccessCommands" in GeneralDict:            
                self.ribbonStructure["quickAccessCommands"] = GeneralDict["quickAccessCommands"]
            if "tabGroups" in self.ribbonStructure and "tabGroups" in GeneralDict:
                self.ribbonStructure["tabGroups"] = GeneralDict["tabGroups"]
                
            # Enable or disable workbenches according to the ribbonStructure
            #
            # Read the preferences
            preferences = App.ParamGet("User parameter:BaseApp/Preferences/Workbenches/")
            disabledWB_String = ""
            # Create a string for the preferences
            disabledWB_List = []
            for WorkBenchItem in self.List_Workbenches:
                WorkBenchName = WorkBenchItem[0]
                WorkBenchTitle = WorkBenchItem[2]
                if "ignoredWorkbenches" in GeneralDict and (WorkBenchTitle in GeneralDict["ignoredWorkbenches"] or WorkBenchName in GeneralDict["ignoredWorkbenches"]):
                    disabledWB_List.append(WorkBenchName)
            for WorkBenchName in disabledWB_List:
                disabledWB_String = disabledWB_String + WorkBenchName + ","
            if disabledWB_String.endswith(","): 
                disabledWB_String = disabledWB_String[:-1]
            # Update the preference
            preferences.SetString("Disabled", disabledWB_String)
            App.saveParameter()
            
            self.DefaultButtonStyle = DefaultSize
            
            # Make sure that there that the structure is correct
            self.CleanRibbonStructure(skipIdCheck=True)
                        
            # get the path for the Json file
            JsonFile = Parameters.RIBBON_STRUCTURE_JSON
            # Writing to sample.json
            with open(JsonFile, "w") as outfile:
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Layout {LayoutName} is applied")
                json.dump(self.ribbonStructure, outfile, indent=4)
        
        # Restart FreeCAD
        StandardFunctions.RestartDialog(includeIcons=True)
                                        
        return
    
    def AddUserLayout(self, LayoutName = "", Dict: dict = {}):
        if bool(Dict) is False:
            Dict = self.workBenchDict
            if bool(Dict) is False:
                Dict = self.ribbonStructure
                 
        # Check if there is a layout folder with default layouts
        UserLayoutDir = os.path.join(ConfigDirectory, "UserLayouts")
        if os.path.exists(UserLayoutDir) is False:
            # Create the directory
            os.makedirs(UserLayoutDir)
        
        #  Create a list of the layouts that are present. Used to fill the dropdown menu
        userLayouts = []
        for root, dirs, files in os.walk(UserLayoutDir):
            for dir in dirs:
                userLayouts.append(dir)
        
        # Get the dialog to enter or select a name
        answer = LayoutName
        if answer == "":
            answer = StandardFunctions.Mbox(text=translate("FreeCAD Ribbon", "Enter a name..."), title="", style=21, default="User_1", stringList=userLayouts)
        if answer == "":
            return
        
        # If the answer is not empty, add the layout to the directory
        if answer is not None and answer != "":
            # Create a folder for the new layout
            dir = os.path.join(UserLayoutDir, answer)
            if os.path.exists(dir):
                shutil.rmtree(dir)
            os.makedirs(dir, exist_ok=True)
            # Create the separate files for each workbench
            for workbench in Dict["workbenches"]:
                # Fill the dict
                workbenchDict = {}
                Standard_Functions_Ribbon.add_keys_nested_dict(workbenchDict, ["workbenches", workbench], endEmpty=True)
                workbenchDict["workbenches"][workbench] = Dict["workbenches"][workbench]
                # If the workbench has a custom toolbar, add its dict as well
                if "customToolbars" in Dict and workbench in Dict["customToolbars"]:
                    Standard_Functions_Ribbon.add_keys_nested_dict(workbenchDict, ["customToolbars", workbench], endEmpty=True)
                    workbenchDict["customToolbars"][workbench].update(Dict["customToolbars"][workbench])
                if "newPanels" in Dict and workbench in Dict["newPanels"]:
                    Standard_Functions_Ribbon.add_keys_nested_dict(workbenchDict, ["newPanels", workbench], endEmpty=True)
                    workbenchDict["newPanels"][workbench].update(Dict["newPanels"][workbench])
                # Define a file
                workbenchFile = os.path.join(UserLayoutDir, answer, f"{workbench}.json")
                # Writing to file
                with open(workbenchFile, "w") as outfile:
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Layout {answer} is added to user layouts")
                    json.dump(workbenchDict, outfile, indent=4)
            
            # Write the general file
            generalDict = {}
            # Add the list with ignored toolbars
            if "ignoredWorkbenches" in Dict:
                Standard_Functions_Ribbon.add_keys_nested_dict(generalDict, ["ignoredWorkbenches"], endEmpty=True)
                generalDict["ignoredWorkbenches"] = Dict["ignoredWorkbenches"]
            if "ignoredToolbars" in Dict:
                Standard_Functions_Ribbon.add_keys_nested_dict(generalDict, ["ignoredToolbars"], endEmpty=True)
                generalDict["ignoredToolbars"] = Dict["ignoredToolbars"]
            # Add the list with icon only toolbars
            if "iconOnlyToolbars" in Dict:
                Standard_Functions_Ribbon.add_keys_nested_dict(generalDict, ["iconOnlyToolbars"], endEmpty=True)
                generalDict["iconOnlyToolbars"] = Dict["iconOnlyToolbars"]
            # Add the list with the quickaccess commands
            if "quickAccessCommands" in Dict:
                Standard_Functions_Ribbon.add_keys_nested_dict(generalDict, ["quickAccessCommands"], endEmpty=True)
                generalDict["quickAccessCommands"] = Dict["quickAccessCommands"]
            if "tabGroups" in Dict:
                # Add the dict with the tabgroups
                Standard_Functions_Ribbon.add_keys_nested_dict(generalDict, ["tabGroups"], endEmpty=True)
                generalDict["tabGroups"] = Dict["tabGroups"]
            if "dropdownButtons" in Dict:
                Standard_Functions_Ribbon.add_keys_nested_dict(generalDict, ["dropdownButtons"], endEmpty=True)
                generalDict["dropdownButtons"].update(Dict["dropdownButtons"])
            if "newPanels" in Dict and "Global" in Dict["newPanels"]:
                Standard_Functions_Ribbon.add_keys_nested_dict(generalDict, ["newPanels", "Global"], endEmpty=True)
                generalDict["newPanels"]["Global"].update(Dict["newPanels"]["Global"])
            
            # Define a file
            GeneralFile = os.path.join(UserLayoutDir, answer, "General.json")
            # Writing to file
            with open(GeneralFile, "w") as outfile:
                json.dump(generalDict, outfile, indent=4)
                    
            # Write the preferences file
            preferencesDict = {}
            preferencesDict['IconSize_Small'] = Parameters_Ribbon.Settings.GetIntSetting('IconSize_Small')
            preferencesDict['IconSize_Medium'] = Parameters_Ribbon.Settings.GetIntSetting('IconSize_Medium')
            preferencesDict['IconSize_Large'] = Parameters_Ribbon.Settings.GetIntSetting('IconSize_Large')
            preferencesDict["Link_IconSizes"] = Parameters_Ribbon.Settings.GetBoolSetting("Link_IconSizes")
            preferencesDict["ShowIconText_Small"] = Parameters_Ribbon.Settings.GetBoolSetting("ShowIconText_Small")
            preferencesDict["ShowIconText_Medium"] = Parameters_Ribbon.Settings.GetBoolSetting("ShowIconText_Medium")
            preferencesDict["ShowIconText_Large"] = Parameters_Ribbon.Settings.GetBoolSetting("ShowIconText_Large")
            preferencesDict['FontSize_Menus'] = Parameters_Ribbon.Settings.GetIntSetting('FontSize_Menus')
            preferencesDict['FontSize_Buttons'] = Parameters_Ribbon.Settings.GetIntSetting('FontSize_Buttons')
            preferencesDict['FontSize_Tabs'] = Parameters_Ribbon.Settings.GetIntSetting('FontSize_Tabs')
            preferencesDict['FontSize_Panels'] = Parameters_Ribbon.Settings.GetIntSetting('FontSize_Panels')
            # Define a file
            PreferencesFile = os.path.join(UserLayoutDir, answer, "Preferences.json")
            # Writing to file
            with open(PreferencesFile, "w") as outfile:
                json.dump(preferencesDict, outfile, indent=4)
        return answer
    
    def RemoveUserLayout(self, LayoutName):
        UserLayoutDir = os.path.join(ConfigDirectory, "UserLayouts", LayoutName)
        if os.path.exists(UserLayoutDir) is False:
            return
        try:
            shutil.rmtree(UserLayoutDir, ignore_errors=True)
        except Exception:
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print("RibbonUI: User layout not completly removed!", 'Warning')
        
        self.contextMenu.close()
        return
    
    OkClicked = []
    CancelClicked = []
    def handleContextMenuAction(self, action):         
        # Perfom the action depending on which button is clicked
        if action == "Start":                        
            if self.CustomizeEnabled is False:
                QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                # QApplication.processEvents(QEventLoop.ProcessEventsFlag.AllEvents)
                
                # Install the patch for dragdrop under wayland
                if len(self.findChildren(EventInspector_Patch_1)) == 0:
                    self.installEventFilter(EventInspector_Patch_1(mw))
                    
                # Enter the customise enviroment
                self.on_Customize_Clicked()
                
                # Set the tabGroup to "All"
                for toolBarAction in QToolBar.actions(self.rightToolBar()):    
                    if toolBarAction is not None and type(toolBarAction) == QWidgetAction and toolBarAction.defaultWidget() is not None:  # noqa: SIM102
                        if toolBarAction.defaultWidget().objectName() == "GroupBox":
                            toolBarAction.defaultWidget().setCurrentIndex(0) 
                
                # Get the data from the data file if the data exists, load the form
                DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
                if os.path.exists(DataFile) is False:
                    Question = translate(
                        "FreeCAD Ribbon",
                        "a data file must be generated first!\n"
                        "Do you want to create one now?\n",
                    )
                    Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
                    if Answer == "yes":
                        CacheFunctions.CreateCache(RestartFreeCAD=True)
                        DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
                    else:
                        self.on_Cancel_Clicked()
                        return
                if os.path.exists(DataFile) is True:
                    # Load the dialog
                    self.AddCommandsDialog  = None
                    self.AddCommandsDialog = LoadAddCommands.LoadDialog(self.List_CommandIcons, self.ribbonStructure, mw).form
                    if Parameters.DOCKED_DIALOGS is False:
                        # Show the form
                        self.AddCommandsDialog.show()
                    else:
                        RibbonLayoutDock = QDockWidget()
                        # set the name of the object and the window title
                        RibbonLayoutDock.setObjectName("AddCommands")
                        RibbonLayoutDock.setWindowTitle("Ribbon Customize")
                        RibbonLayoutDock.setContentsMargins(0, 0, 0, 0)
                        RibbonLayoutDock.setWidget(self.AddCommandsDialog)                            
                        # Set the allowed areas to dock
                        RibbonLayoutDock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea|Qt.DockWidgetArea.RightDockWidgetArea)
                        # Add the custom context menu for dockwidgets
                        RibbonLayoutDock.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
                        RibbonLayoutDock.customContextMenuRequested.connect(lambda pos: self.contextMenu_Panels_ToolBars(pos))
                        # Add the dockwidget
                        mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, RibbonLayoutDock, Qt.Orientation.Horizontal)
                
                while QApplication.overrideCursor() is not None:
                    QApplication.restoreOverrideCursor()
                return
            if self.CustomizeEnabled is True:
                QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                QApplication.processEvents(QEventLoop.ProcessEventsFlag.AllEvents)
                
                # Make sure the quickaccess toolbar is up-to-date  
                List = []              
                for child in self.quickAccessToolBar().findChildren(QToolButton):
                    try:
                        if type(child) is QuickAccessSeparator or type(child) is QuickAccessToolButton or type(child) is DragTargetIndicator:
                            List.append(child.objectName())
                            child.deleteLater()
                    except Exception:
                        pass  
                # Create new buttons and add them to the quick acces toolbar based on the original order
                self.workBenchDict["quickAccessCommands"] = List
                for commandName in self.workBenchDict["quickAccessCommands"]:
                    button = self.CreateToolBarButtonFromCommand(commandName=commandName)
                    self.addQuickAccessButton(button)
                
                for category in self.CustomizedCategories:
                    self.setCurrentCategory(category)
                    self.on_Ok_Clicked()
                if len(self.CustomizedCategories) == 0:
                    self.on_Ok_Clicked()
                self.CustomizedCategories.clear()
                
                # Remove the eventFilter for the drag/drop patch
                self.removeEventFilter(self.findChild(EventInspector_Patch_1))
                
                # Restore the original cursor
                while QApplication.overrideCursor() is not None:
                    QApplication.restoreOverrideCursor()
                return

        if action == "Cancel":
            # Roll all changes back for the quick access toolbar
            for category in self.CustomizedCategories:
                self.setCurrentCategory(category)
                if self.currentCategory().objectName() not in self.CancelClicked:     
                    self.on_Cancel_Clicked()
            if len(self.CustomizedCategories) == 0 and self.currentCategory().objectName() not in self.CancelClicked:
                self.on_Cancel_Clicked()
                
            # Restore the quickaccess toolbar
            for action in self.quickAccessToolBar().actions():
                for button in self.QuickAccessButtonsToReverse:
                    if button.objectName() == action.defaultWidget().objectName():
                        self.quickAccessToolBar().removeAction(action)
                        action.deleteLater()
            
            # Clear the lists
            self.CustomizedCategories.clear()
            self.OriginalPanelsToRemove.clear()
            self.CustomPanelsToRestore.clear()                        
            self.CancelClicked.clear()
            self.QuickAccessButtonsToReverse.clear()
            
            # Remove the eventFilter for the wayland patch
            self.removeEventFilter(self.findChild(EventInspector_Patch_1))

            # Clear the workbench dict
            self.workBenchDict.clear()   
            
            # For some reason, if the first tab is not activated, it will move to the end after closing the dialog
            # Move it back based on the orderstring
            OrderString = Parameters.TAB_ORDER
            orderList = OrderString.split(",")
            for i in range(self.tabBar().count()):
                if self.tabBar().tabData(i) == orderList[0]:
                    self.tabBar().moveTab(i,0)
                    
            # Make sure that the tooltip has the correct color settings
            styleSheet = self.tabBar().styleSheet()
            self.tabBar().setStyleSheet(styleSheet + """\nQToolTip {
                        background-color: #FFFFE1;
                        color: black;
                        border: black solid 1px;
                        border-radius: 2px;
                        }""")
        return
    
    def on_Customize_Clicked(self):
        # Get the name of the current workbench
        workbenchName = self.currentCategory().objectName()
        if self.currentCategory() not in self.CustomizedCategories:
            self.CustomizedCategories.append(self.currentCategory())
        self.CurrentCategoryToRestore = self.currentCategory()
        
        # add keys if they don´t exist
        Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName], endEmpty=True)
        Standard_Functions_Ribbon.add_keys_nested_dict(self.ribbonStructure, ["workbenches", workbenchName], endEmpty=True) # Just to prevent any errors
        # Create the workbench dict
        self.workBenchDict["workbenches"] = self.ribbonStructure["workbenches"]
        self.workBenchDict["quickAccessCommands"] = self.ribbonStructure["quickAccessCommands"]
        self.workBenchDict["newPanels"] = self.ribbonStructure["newPanels"]
        self.workBenchDict["dropdownButtons"] = self.ribbonStructure["dropdownButtons"]
        self.workBenchDict["ignoredToolbars"] = self.ribbonStructure["ignoredToolbars"]
        self.workBenchDict["ignoredWorkbenches"] = self.ribbonStructure["ignoredWorkbenches"]
        self.workBenchDict["iconOnlyToolbars"] = self.ribbonStructure["iconOnlyToolbars"]
        self.workBenchDict["customToolbars"] = self.ribbonStructure["customToolbars"]
        # Store all current macrobuttons
        # Get the data from the parameters   
        MacroGroup = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
        macroButtons = MacroGroup.GetGroups()
        for macrobutton in macroButtons:
            # Make sure the dict has a key for this macrobutton
            Standard_Functions_Ribbon.add_keys_nested_dict(self.CurrentMacroButtons, [macrobutton], endEmpty=True)
                        
            # Store the macro button
            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{macrobutton}")
            self.CurrentMacroButtons[macrobutton]["Script"] = preferences.GetString("Script")
            self.CurrentMacroButtons[macrobutton]["Accel"] = preferences.GetString("Accel")
            self.CurrentMacroButtons[macrobutton]["Tooltip"] = preferences.GetString("Tooltip")
            self.CurrentMacroButtons[macrobutton]["Menu"] = preferences.GetString("Menu")
            self.CurrentMacroButtons[macrobutton]["Pixmap"] = preferences.GetString("Pixmap")
            self.CurrentMacroButtons[macrobutton]["WhatsThis"] = preferences.GetString("WhatsThis")
            self.CurrentMacroButtons[macrobutton]["System"] = preferences.GetBool("System")
        
        # Show the comboBox and delete button for the tabgroups
        DeleteButtonOff = False
        for action in QToolBar.actions(self.rightToolBar()):    
            if action is not None and type(action) == QWidgetAction and action.defaultWidget() is not None:  # noqa: SIM102
                if action.defaultWidget().objectName() == "GroupBox" :
                    action.setVisible(True)                
                    if action.defaultWidget().currentText() == translate("FreeCAD Ribbon", "All"):
                        DeleteButtonOff = True
        for action in QToolBar.actions(self.rightToolBar()):
           if action is not None and type(action) == QWidgetAction and action.defaultWidget() is not None:  # noqa: SIM102
                if action.defaultWidget().objectName() == "DeleteGroupButton":
                    action.setVisible(True)
                    if DeleteButtonOff is True:
                        action.defaultWidget().setDisabled(True)
        
        # Load the dialog
        # 
        # Get the form
        DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
        if os.path.exists(DataFile) is False:
            Question = translate(
                "FreeCAD Ribbon",
                "a data file must be generated first!\n"
                "Do you want to create one now?\n",
            )
            Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
            if Answer == "yes":
                CacheFunctions.CreateCache(RestartFreeCAD=True)
                DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
            else:
                self.on_Cancel_Clicked()
                return
                
       # Set a stylesheet to indicate that you are in the customize enviroment
        HoverColor = StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
        Color = StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
        Addition = (
        """RibbonCategory, QToolBar {
            border-top: 0.5px solid red;
            background: """
            + Color +
        """;}
        RibbonPanelTitle:hover {
            background: 0.5px solid """
            + HoverColor
            + """;
            RibbonToolButton {
                background: 0.5px solid """
            + HoverColor
            + """;
            }
        }""")
        StyleSheet = self.StyleSheet + Addition
        self.currentCategory().setStyleSheet(StyleSheet)
        self.quickAccessToolBar().setStyleSheet(StyleSheet)
        self.CustomizeEnabled = True
                                                               
        # Store the workbench name as the last customized name
        self.LastCustomized = [workbenchName, self.currentCategory().title()]
        
        # Store the state of the buttons
        for title, objPanel in self.currentCategory().panels().items():
            try:
                panelName = objPanel.objectName()
                gridLayout: QGridLayout = objPanel._actionsLayout
                for n in range(gridLayout.count()):
                    try:
                        control: QToolButton = gridLayout.itemAt(n).widget().findChild(CustomControls)
                        if control is not None:
                            StandardFunctions.add_keys_nested_dict(self.ButtonState, [panelName, control.actions().data()])
                            self.ButtonState[panelName][control.actions().data()] = control.actions().isEnabled()
                    except:  # noqa: E722
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
            except:  # noqa: E722
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI: {title} had a problem with storing the state of its buttons\n{traceback.format_exc()}", 'Warning')
                pass

        # Enable all buttons, so you can access them with a right click
        self.actionList = []
                                
        # Create all order lists and commands, incase they are not all present
        dictPanels = self.currentCategory().panels()
        # for panel in self.HiddenPanels:
        #     dictPanels[panel.title()] = panel
        for title, objPanel in dictPanels.items():            
            # Test if the panel is not already deleted.
            # This is needed, if a combined panel was added and then removed by clicking cancel
            try:
                objPanel.objectName()
            except:
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI: {title} had an error\n{traceback.format_exc()}")
                continue
            # If panels are just removed in this session, they might be still present int the panel list of this category
            # Make sure by comparing the panel with the panels that are replaced by a new custom panel and close it.
            skip = False
            if workbenchName in self.workBenchDict["customToolbars"]:
                for toolbar in self.workBenchDict["customToolbars"][workbenchName].keys():
                    if "commands" in self.workBenchDict["customToolbars"][workbenchName][toolbar]:
                        for toolbar in self.workBenchDict["customToolbars"][workbenchName][toolbar]["commands"].values():
                            if toolbar == objPanel.objectName():
                                skip = True
            for panel in self.RemovedPanels:
                try:
                    if panel.objectName() == objPanel.objectName():
                        skip = True   
                except:  # noqa: E722
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')        
            if skip is True:
                objPanel.close()
            # If  the panel is not replaced by a custom panel, show it
            if skip is False:            
                objPanel.show()
                # Get the panel name and the gridlayout
                panelName = objPanel.objectName()
                gridLayout: QGridLayout = objPanel._actionsLayout
                
                # show the enable checkboxes  
                titleLayout: QHBoxLayout = objPanel._titleLayout
                EnableControl = titleLayout.itemAt(0).widget()
                if EnableControl is not None:
                    EnableControl.setEnabled(True)
                    EnableControl.setVisible(True)
                # if panel titles are hidden, show them
                if Parameters.HIDE_TITLEBAR_FC:
                    objPanel._titleWidget.show()
                    offset = 0
                    # Adjust heights
                    objPanel.setFixedHeight(objPanel.height() + self.panelTitleheight + offset)
                    self.currentCategory().setMaximumHeight(
                        self.RibbonHeight - self.RibbonMinimalHeight - 3 + self.panelTitleheight + offset
                    )
                    self.setRibbonHeight(self.RibbonHeight + self.panelTitleheight + offset)
                    TB: QDockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
                    TB.setFixedHeight(self.RibbonHeight + self.panelTitleheight + offset)          
                
                # Recreate the order list for the new panel. 
                # This makes sure that all controls are added to the order list
                orderList = []
                for n in range(gridLayout.count()):
                    control = gridLayout.itemAt(n).widget().findChild(CustomControls)
                    if control is not None and control.objectName() != "qt_toolbutton_menubutton" and control.objectName() != "qt_toolbar_ext_button":
                        # Update the orderlist
                        command = self.ReturnCommand_string(self.workBenchDict, objPanel, control)
                        if command != "" and command is not None:
                            orderList.append(command)

                            # Add the command if they don't exist
                            Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panelName, "commands", command, "size"], "small")
                            # Set the sizes
                            style = control.ButtonStyle
                            if style == RibbonButtonStyle.Small:
                                self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][command]["size"] = "small"
                            if style == RibbonButtonStyle.Medium:
                                self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][command]["size"] = "medium"
                            if style == RibbonButtonStyle.Large:
                                self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][command]["size"] = "large"
                    
                    separator = gridLayout.itemAt(n).widget().findChild(CustomSeparator)
                    if separator is not None:
                        # Set the separator enabled, so that hovering works
                        separator.setEnabled(True)
                        # Make the separator wider, for easier clicking
                        separator.setFixedWidth(16)
                        # Add the separator to the orderlist
                        orderList.append(separator.objectName())
                                                    
                    # Write the order list
                    Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panelName, "order"], endEmpty=True)                         
                    self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["order"] = orderList                                                        

                    
                # If the panel has an overflow menu, replace it with a complete (long) panel
                if objPanel.panelOptionButton().isVisible():
                    newPanel = self.CreatePanel(workbenchName=workbenchName, panelName=objPanel.objectName(), addPanel=False, Dict=self.workBenchDict, ignoreColumnLimit=True, showEnableControl=True, enableSeparator=True, ActivateButtons=True)                                
                    replacedPanel = self.currentCategory().replacePanel(objPanel, newPanel)
                    # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
                    self.setPanelProperties(replacedPanel)
                    # Add the newPanel to the list of longPanels
                    self.longPanels.append(newPanel)
                    # Close the old panel
                    objPanel.close()
                    
                    # Recreate the order list from the new panel
                    # Get the panel name and the gridlayout
                    panelName = newPanel.objectName()
                    gridLayout: QGridLayout = newPanel._actionsLayout
                    for n in range(gridLayout.count()):
                        control = gridLayout.itemAt(n).widget().findChild(CustomControls)
                        if control is not None:                                                                       
                            # Update the orderlist
                            command = self.ReturnCommand_string(self.workBenchDict, newPanel, control)
                            if command != "" and command is not None:
                                orderList.append(command)

                            # Add the command if they don't exist
                            Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panelName, "commands", command, "size"], "small")
                            # Set the sizes
                            style = control.ButtonStyle
                            if style == RibbonButtonStyle.Small:
                                self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][command]["size"] = "small"
                            if style == RibbonButtonStyle.Medium:
                                self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][command]["size"] = "medium"
                            if style == RibbonButtonStyle.Large:
                                self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][command]["size"] = "large"

                        separator = gridLayout.itemAt(n).widget().findChild(CustomSeparator)
                        if separator is not None:
                            # Set the separator enabled, so that hovering works
                            separator.setEnabled(True)
                            # Make the separator wider, for easier clicking
                            separator.setFixedWidth(16)
                            # Add the separator to the orderlist
                            orderList.append(separator.objectName())
                                                
                # Write the order list
                Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panelName, "order"], [])                         
                self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["order"] = orderList                                      
            
            # Show hidden tabs
            for i in range(self.tabBar().count()):
                tabData = self.tabBar().tabData(i)  
                # For some reason, you need to set a tabButton. Otherwise the tab won appear
                self.tabBar().setTabButton(i, QTabBar.ButtonPosition.RightSide, None)
                # Set the tab visible
                self.tabBar().setTabVisible(i, True)         
                # Set the checkbox enabled
                if tabData in self.ribbonStructure["workbenches"]:  # noqa: SIM102
                    # If enabled is present, set the checkbox accordingly
                    if "Enabled" in self.ribbonStructure["workbenches"][tabData] and type(self.ribbonStructure["workbenches"][tabData]["Enabled"]) is bool:  # noqa: SIM102
                        self.tabBar().setTabEnabled(i, self.ribbonStructure["workbenches"][tabData]["Enabled"])
                        if not self.tabBar().isTabEnabled(i):
                            # Change the text color
                            self.tabBar().setStyleSheet(
                                """QTabBar::tab:disabled {color: """
                                + mw.palette().color(mw.palette().ColorGroup.Disabled, mw.palette().ColorRole.Text).name()
                                + """;}"""
                            )
                            self.tabBar().update()
                        else:
                            self.tabBar().setTabTextColor(i, StyleMapping_Ribbon.ReturnStyleItem("FontColor"))
                    # If enabled is not present, set the checkbox checked by default
                    if "Enabled" not in self.ribbonStructure["workbenches"][tabData]:  # noqa: SIM102
                        self.tabBar().setTabEnabled(i, True)     
                        self.tabBar().setTabTextColor(i, StyleMapping_Ribbon.ReturnStyleItem("FontColor"))             
        
        # Make sure that the tooltip has the correct color settings
        styleSheet = self.tabBar().styleSheet()
        self.tabBar().setStyleSheet(styleSheet + """\nQToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }""")
        return
    
    def on_ApplyClicked(self):
        # Run the ok function without closing the dialog
        self.on_Ok_Clicked(CloseDialog=False)
        return
    
    
    def on_Ok_Clicked(self, workbenchName = "", CloseDialog = True):
        # Get the name of the current workbench
        if workbenchName == "":
            workbenchName = self.currentCategory().objectName()
            
        # Check if the cancel action is already done for this workbench
        if workbenchName in self.OkClicked:
            return
        # If the workbench is not yet in the cancel list, add it
        if not workbenchName in self.OkClicked and CloseDialog:
            self.OkClicked.append(workbenchName)

        # Set stylesheets
        if CloseDialog is True:            
            self.currentCategory().setStyleSheet(self.StyleSheet)
            Color = StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            Addition = (
            """RibbonCategory, QToolBar {
                background: """
                + Color +
            """;}"""
            )
            self.StyleSheet = self.StyleSheet + Addition
            self.quickAccessToolBar().setStyleSheet(self.StyleSheet)
            
            # Set the state for the enviroment to False again
            self.CustomizeEnabled = False
            
            # Return the original state of the buttons
            for item in self.actionList:
                if item[1] is False:
                    item[0].setDisabled(True)
                else:
                    item[0].setEnabled(True)

        # Restore the original panel with the overflow menu
        dictPanels = self.currentCategory().panels()
        for title, objPanel in dictPanels.items():
            # Test iff the panel is not already deleted.
            # This is needed, if a combined panel was added and then removed by clicking cancel
            try:
                objPanel.objectName()
            except:  # noqa: E722
                if Parameters.DEBUG_MODE:
                    e = traceback.format_exc()
                    StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                continue
            
            # If it is an new panel without a set title, remove it
            if objPanel.title() == "<New panel>" or objPanel.title() == "":
                try:
                    objPanel.close()
                except:  # noqa: E722
                    if Parameters.DEBUG_MODE:
                        e = traceback.format_exc()
                        StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                continue
            
            IsRemoved = False
            for panel in self.RemovedPanels:
                try:
                    if panel.objectName() == objPanel.objectName():
                        IsRemoved = True
                except:  # noqa: E722
                    if Parameters.DEBUG_MODE:
                        e = traceback.format_exc()
                        StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
            
            # If it is a newPanel make sure it is stored in the workbenchDict. 
            # It should already present, but for some reason the dict can be reset before Ok is clicked
            if objPanel.objectName().endswith("_newPanel") and IsRemoved is False:
                # Get the panel name and the gridlayout
                panelName = objPanel.objectName()
                gridLayout: QGridLayout = objPanel._actionsLayout
                cmdList = []                
                for n in range(gridLayout.count()):
                    control = gridLayout.itemAt(n).widget().findChild(CustomControls)
                    if control is not None:
                        CommandWB = ""
                        for CommandItem in self.List_Commands:
                            if CommandItem[0] == control.objectName():
                                CommandWB = CommandItem[3]
                                cmdList.append([control.objectName(), CommandWB])
                    
                if ("IsGlobal" not in self.workBenchDict["workbenches"][workbenchName]["toolbars"][objPanel.objectName()]
                    or ("IsGlobal" in self.workBenchDict["workbenches"][workbenchName]["toolbars"][objPanel.objectName()] 
                    and self.workBenchDict["workbenches"][workbenchName]["toolbars"][objPanel.objectName()]["IsGlobal"] is False)
                ):
                    StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["newPanels", workbenchName, objPanel.objectName()], default=[])
                    self.workBenchDict["newPanels"][workbenchName][title] = cmdList
                if "IsGlobal" in self.workBenchDict["workbenches"][workbenchName]["toolbars"][objPanel.objectName()] and self.workBenchDict["workbenches"][workbenchName]["toolbars"][objPanel.objectName()]["IsGlobal"] is True:
                    StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["newPanels", "Global", objPanel.objectName()], default=[])
                    self.workBenchDict["newPanels"]["Global"][title] = cmdList
  
            # hide the enable checkboxes and hide the panel if it is unchecked
            titleLayout: QHBoxLayout = objPanel._titleLayout
            EnableControl = titleLayout.itemAt(0).widget()
            if EnableControl is not None and CloseDialog is True and IsRemoved is False:
                if EnableControl.checkState() == Qt.CheckState.Unchecked:
                    # Hide the panel
                    objPanel.hide()
                    self.HiddenPanels.append(objPanel)
                    # Write the state to the structure
                    StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", objPanel.objectName(), "Enabled"], endEmpty=True)
                    self.workBenchDict["workbenches"][workbenchName]["toolbars"][objPanel.objectName()]["Enabled"] = False
                    # If it is not a new panel, add the current panel to temporary panel dict
                    continue
                if EnableControl.checkState() == Qt.CheckState.Checked:
                    # Write the state to the structure
                    StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", objPanel.objectName(), "Enabled"], endEmpty=True)
                    self.workBenchDict["workbenches"][workbenchName]["toolbars"][objPanel.objectName()]["Enabled"] = True
                    objPanel.show()
                EnableControl.setVisible(not CloseDialog)

            # Create a bool to state if a panel is new or not
            IsNewPanel = False                            
            for longPanel in self.longPanels:
                # Test if the panel is not already deleted.
                # This is needed, if a combined panel was added and then removed by clicking cancel
                try:
                    longPanel.objectName()
                except Exception:
                    continue
                
                if longPanel.objectName() == objPanel.objectName() and longPanel.objectName() != "" and objPanel.objectName() != "":
                    # Skip disabled panels
                    if (
                        longPanel.objectName() in self.workBenchDict["workbenches"][workbenchName]["toolbars"] 
                        and "Enabled" in self.workBenchDict["workbenches"][workbenchName]["toolbars"][longPanel.objectName()]
                        and self.workBenchDict["workbenches"][workbenchName]["toolbars"][longPanel.objectName()]["Enabled"] is False
                        ):
                        continue      
                    # Skip empty panels
                    if (
                        longPanel.objectName() in self.workBenchDict["workbenches"][workbenchName]["toolbars"] 
                        and "commands" not in self.workBenchDict["workbenches"][workbenchName]["toolbars"][longPanel.objectName()]
                        ):
                        longPanel.close()
                        continue                         
                    
                    # Create a panel and replace the long panel with this one
                    if CloseDialog is True:
                        newPanel = self.CreatePanel(workbenchName=workbenchName, panelName=objPanel.objectName(), addPanel=False, Dict=self.workBenchDict, ActivateButtons=True)  
                        if newPanel is not None:
                            # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
                            self.setPanelProperties(newPanel)
                            try:
                                self.currentCategory().replacePanel(longPanel, newPanel)
                            except Exception:
                                pass
                            try:
                                self.currentCategory().replacePanel(objPanel, newPanel)
                            except Exception:
                                pass
                            # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
                            self.setPanelProperties(newPanel)
                            # Close the old panel
                            objPanel.deleteLater()
                            longPanel.deleteLater()
                            # Update the temporary panel dict
                            dictPanels[title] = newPanel
                            # Set the bool to True
                            IsNewPanel = True
                            break
            # If it is not a new panel, add the current panel to temporary panel dict
            if IsNewPanel is False:
                dictPanels[title] = objPanel
                                            
        self.currentCategory().panels().update(dictPanels)
        
        # Set the buttonstate back as it was
        for title, objPanel in self.currentCategory().panels().items():
            # Test if the panel is not already deleted.
            # This is needed, if a combined panel was added and then removed by clicking cancel
            try:
                objPanel.objectName()
            except Exception:
                continue
            
            # Get the panel name and the gridlayout
            panelName = objPanel.objectName()
            gridLayout: QGridLayout = objPanel._actionsLayout
            for n in range(gridLayout.count()):
                control = gridLayout.itemAt(n).widget().findChild(CustomControls)
                if control is not None and CloseDialog is True:
                    try:
                        ButtonState = self.ButtonState[panelName][control.actions().data()]
                        control.actions().setEnabled(ButtonState)
                    except Exception:
                        pass
                
                separator = gridLayout.itemAt(n).widget().findChild(CustomSeparator)
                if separator is not None:
                    # Disable the separators to avoid highlighting when hovering
                    separator.setEnabled(False)
                    # Set the separator to its original width
                    separator.setFixedWidth(6)
            
            # if panel titles are hidden, set the height of the dockwidget back as it was
            if Parameters.HIDE_TITLEBAR_FC:
                TB: QDockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
                TB.setFixedHeight(self.RibbonHeight)  
                                                                   
        # Clear the list with the long panels, so that it can be filled again next time
        self.longPanels.clear()
        
        if CloseDialog is True:
            for panel in self.RemovedPanels:
                try:
                    self.currentCategory().removePanel(panel.objectName())
                    panel.close()
                except Exception:
                    pass

        # Set the tab visible or invisible based on checkstate only when clicked OK
        if CloseDialog:
            for i in range(self.tabBar().count()):
                workbenchName_tab = self.tabBar().tabData(i)
                
                if workbenchName_tab in self.workBenchDict["workbenches"]:  # noqa: SIM102
                    # Add the command if they don't exist
                    Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName_tab, "Enabled"], True)
                    
                    if "Enabled" in self.workBenchDict["workbenches"][workbenchName_tab]:  # noqa: SIM102
                        if self.tabBar().isTabEnabled(i):                        
                            # Set the state
                            self.workBenchDict["workbenches"][workbenchName_tab]["Enabled"] = True
                            # Make sure to set the tab visible
                            self.tabBar().setTabVisible(i, True)  
                        else:
                            self.workBenchDict["workbenches"][workbenchName_tab]["Enabled"] = False
                            # Make sure to set the tab hidden
                            self.tabBar().setTabEnabled(i, True)
                            self.tabBar().setTabVisible(i, False)
                    # If enabled is not present, set the tab always visible
                    else:
                        # Make sure to set the tab visible
                        self.tabBar().setTabVisible(i, True)        

        # update the ribbonstructure before writing it to disk
        if "quickAccessCommands" in self.workBenchDict:
            self.ribbonStructure["quickAccessCommands"] = self.workBenchDict["quickAccessCommands"]
        if "newPanels" in self.workBenchDict:
            self.ribbonStructure["newPanels"] = self.workBenchDict["newPanels"]
        if "dropdownButtons" in self.workBenchDict: 
            self.ribbonStructure["dropdownButtons"] = self.workBenchDict["dropdownButtons"]
        if "ignoredToolbars" in self.workBenchDict:
            self.ribbonStructure["ignoredToolbars"] = self.workBenchDict["ignoredToolbars"]
        if "ignoredWorkbenches" in self.workBenchDict:
            self.ribbonStructure["ignoredWorkbenches"] = self.workBenchDict["ignoredWorkbenches"]
        if "iconOnlyToolbars" in self.workBenchDict:
            self.ribbonStructure["iconOnlyToolbars"] = self.workBenchDict["iconOnlyToolbars"]
        if "customToolbars" in self.workBenchDict:
            self.ribbonStructure["customToolbars"] = self.workBenchDict["customToolbars"]
        
        for WorkBench in self.workBenchDict["workbenches"].keys():
            self.ribbonStructure["workbenches"][WorkBench] = self.workBenchDict["workbenches"][WorkBench]
                  
        # Check the newPanels for empty panels
        for workbench in self.ribbonStructure["newPanels"]:
            for panel in self.ribbonStructure["newPanels"][workbench]:
                if type(panel) is list and len(panel) == 0:
                    del self.ribbonStructure["newPanels"][workbench][panel]
                    
        # Store the tab order to FreeCAD
        OrderString = ""
        for i in range(self.tabBar().count()):
            OrderString = OrderString + ","+ self.tabBar().tabData(i)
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

        # Writing to ribbonStructure.json
        JsonFile = Parameters.RIBBON_STRUCTURE_JSON
        with open(JsonFile, "w") as outfile:
            # Print a message
            StandardFunctions.Print(translate("FreeCAD Ribbon", f"Ribbon UI: Changes are saved for {workbenchName}."))
            json.dump(self.ribbonStructure, outfile, indent=4)
                    
        # Clear the panel lists
        self.HiddenPanels.clear()
        self.AddedPanels.clear()
        self.RemovedPanels.clear()
        
        # Activate the stored category when the customise enviroment was started
        self.setCurrentCategory(self.CurrentCategoryToRestore)
        self.hideClassicToolbars() 
        
        # Close the AddCommands dialog
        if CloseDialog is True:
            if self.AddCommandsDialog is not None:
                self.AddCommandsDialog.close()
                self.AddCommandsDialog = None
                # Close the dockwidget if there is one
                DockWidget = mw.findChild(QDockWidget, "AddCommands")
                if DockWidget is not None:
                    DockWidget.deleteLater()  
        
            # Clear the workbench dict
            self.workBenchDict.clear()
            
            # For some reason, if the first tab is not activated, it will move to the end after closing the dialog
            # Move it back based on the orderstring
            orderList = OrderString.split(",")
            for i in range(self.tabBar().count()):
                if self.tabBar().tabData(i) == orderList[0]:
                    self.tabBar().moveTab(i,0)
                    
        # Make sure that the tooltip has the correct color settings
        styleSheet = self.tabBar().styleSheet()
        self.tabBar().setStyleSheet(styleSheet + """\nQToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }""")
        return
    
    def on_Cancel_Clicked(self): 
        # If apply (or OK is clicked, but doesn do anything) and afterwards cancel, just return
        if self.OkClicked:
            return 
        
        # Get the name of the current workbench
        workbenchName = self.currentCategory().objectName()
        
        # Check if the cancel action is already done for this workbench
        if workbenchName in self.CancelClicked:
            return
        # If the workbench is not yet in the cancel list, add it
        if not workbenchName in self.CancelClicked:
            self.CancelClicked.append(workbenchName)
            
        # Update or create the macrobuttons
        for macroButton in self.CurrentMacroButtons:
            MacroButtonGroup = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{str(macroButton)}")
            MacroButtonGroup.SetString("Menu", self.CurrentMacroButtons[macroButton]["Menu"])
            MacroButtonGroup.SetString("Script", self.CurrentMacroButtons[macroButton]["Script"])
            MacroButtonGroup.SetString("Accel", self.CurrentMacroButtons[macroButton]["Accel"])
            MacroButtonGroup.SetString("Tooltip", self.CurrentMacroButtons[macroButton]["Tooltip"])
            MacroButtonGroup.SetString("Pixmap", self.CurrentMacroButtons[macroButton]["Pixmap"])
            MacroButtonGroup.SetString("WhatsThis", self.CurrentMacroButtons[macroButton]["WhatsThis"])
            MacroButtonGroup.SetBool("System", self.CurrentMacroButtons[macroButton]["System"])
        
        # Set stylesheets
        self.currentCategory().setStyleSheet(self.StyleSheet)
        Color = StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
        Addition = (
        """RibbonCategory, QToolBar {
            background: """
            + Color +
        """;}"""
        )
        self.StyleSheet = self.StyleSheet + Addition
        self.quickAccessToolBar().setStyleSheet(self.StyleSheet)
        
        # Hide the comboBox and delete button for the tabgroups
        for action in QToolBar.actions(self.rightToolBar()):    
            if action is not None and type(action) == QWidgetAction and action.defaultWidget() is not None:  # noqa: SIM102
                if action.defaultWidget().objectName() == "GroupBox":
                    action.setVisible(True)
                    if action.defaultWidget().count() <= 1:
                        action.setVisible(False)
        for action in QToolBar.actions(self.rightToolBar()):
            if action is not None and type(action) == QWidgetAction and action.defaultWidget() is not None:  # noqa: SIM102
                    if action.defaultWidget().objectName() == "DeleteGroupButton":
                        action.setVisible(False)
        
        # set the boolan for the enviroment state to False
        self.CustomizeEnabled = False
        
        # Change the height of the ribbon for the border line
        self.currentCategory().setMinimumHeight(
            self.RibbonHeight - self.RibbonMinimalHeight - 3
        )
        self.currentCategory().setMaximumHeight(
            self.RibbonHeight - self.RibbonMinimalHeight - 3
        )
        
        # read ribbon structure from JSON file
        Dict = {}
        with open(Parameters.RIBBON_STRUCTURE_JSON, "r") as file:
            Dict.update(json.load(file))
        
        # Restore the original panels
        dictPanels = self.currentCategory().panels()
        for title, objPanel in dictPanels.items():
            # Test if the panel is not already deleted.
            # This is needed, if a combined panel was added and then removed by clicking cancel
            try:
                objPanel.objectName()
            except Exception:
                continue
            # If it is an new panel without a set title, remove it
            if objPanel.title() == "<New panel>":
                objPanel.close()
                continue
            # If the panel is not in the ribbon structure, remove it
            if "toolbars" in Dict["workbenches"][workbenchName] and objPanel.objectName() not in Dict["workbenches"][workbenchName]["toolbars"]:                
                objPanel.close()
                continue
            if objPanel in self.AddedPanels:
                objPanel.close()
                continue
            
            # Create a panel and replace the long panel with this one
            newPanel = self.CreatePanel(workbenchName=workbenchName, panelName=objPanel.objectName(), addPanel=False, Dict=Dict, ActivateWorkbench=False)
            if newPanel is None:
                continue
            # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
            self.setPanelProperties(newPanel)
            # replace th panel with the new panel
            self.currentCategory().replacePanel(objPanel, newPanel)
            # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
            # if newPanel is not None:
            self.setPanelProperties(newPanel)
            # Update the panel dict   
            self.currentCategory().panels()[title] = newPanel
            # Close the old panel
            objPanel.close()
            
            # Set the buttonstate back as it was
            panelName = newPanel.objectName()
            gridLayout: QGridLayout = newPanel._actionsLayout
            for n in range(gridLayout.count()):
                control = gridLayout.itemAt(n).widget().findChild(CustomControls)
                if control is not None:
                    try:
                        ButtonState = self.ButtonState[panelName][control.actions().data()]
                        control.actions().setEnabled(ButtonState)
                    except Exception:  # noqa: BLE001, S110
                        pass
                
                separator = gridLayout.itemAt(n).widget().findChild(CustomSeparator)
                if separator is not None:
                    # Disable the separators to avoid highlighting when hovering
                    separator.setEnabled(False)
                    # Set the separator to its original width
                    separator.setFixedWidth(6)
                                                                                         
            # Hide the panels that are toggled off
            titleLayout: QHBoxLayout = newPanel._titleLayout
            EnableControl: Toggle = titleLayout.itemAt(0).widget()
            if EnableControl is not None and EnableControl.isChecked() is False:   # pyright: ignore[reportUnnecessaryComparison]
                newPanel.hide()
                    
            # if panel titles are hidden, set the height of the dockwidget back as it was
            if Parameters.HIDE_TITLEBAR_FC:
                TB: QDockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
                TB.setFixedHeight(self.RibbonHeight)  
        
        # Hide tabs if they are set to hidden         
        for i in range(self.tabBar().count()):
            if workbenchName == self.tabBar().tabData(i):
                # Make sure to set the tab visible
                if workbenchName in Dict["workbenches"] and "Enabled" in Dict["workbenches"][workbenchName]:
                    if Dict["workbenches"][workbenchName]["Enabled"] is True:
                        # Make sure to set the tab visible
                        self.tabBar().setTabVisible(i, True)  
                    else:
                        # Make sure to set the tab hidden
                        self.tabBar().setTabEnabled(i, True)
                        self.tabBar().setTabVisible(i, False)
                # If enabled is not present, set the tab always visible
                else:
                    # Make sure to set the tab visible
                    self.tabBar().setTabVisible(i, True) 
                self.tabBar().setTabButton(i, QTabBar.ButtonPosition.RightSide, None)

        # Restore closed panels
        for addedPanel in self.RemovedPanels:
            try:
                addedPanel.show()
            except:  # noqa: E722
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                pass
            
        # Restore any custom panel
        # Get the custom panels and add them to the list of toolbars
        try:
            for addedPanel in self.CustomPanelsToRestore:
                # Show the panel again
                try:
                    addedPanel.show()
                except Exception: # noqa: BLE001, S110
                    pass
                # Check the customtoolbar dict for panels that were replaced by this panel and should be closed
                for command, toolbar in Dict["customToolbars"][workbenchName][addedPanel.objectName()]["commands"].items():
                    for panelName, panelObject in  self.currentCategory().panels().items():
                        if panelObject.title() == toolbar or panelObject.objectName() == toolbar:
                            panelObject.close()
                    for longPanel in self.longPanels:
                        if longPanel.title() == toolbar or longPanel.objectName() == toolbar:
                            longPanel.close()
          
        except:  # noqa: E722
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            pass
        
        # Remove any newly added panels
        try:
            for addedPanel in self.AddedPanels:
                addedPanel.close()
                addedPanel.deleteLater()
                self.AddedPanels.remove(addedPanel)
                try:                
                    self.currentCategory().removeWidget(addedPanel)
                    del self.currentCategory().panels()[addedPanel.objectName()]
                except Exception: # noqa: BLE001, S110
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    pass              
                else:
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI: a newly added panel ({addedPanel.objectName()}) was not removed during rollback")
                try:                
                    Dict["newPanels"][workbenchName] = StandardFunctions.remove_keys_with_values(Dict["newPanels"][workbenchName], addedPanel.objectName())
                except Exception: # noqa: BLE001, S110
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    pass       
                try:                
                    Dict["newPanels"]["Global"] = StandardFunctions.remove_keys_with_values(Dict["newPanels"]["Global"], addedPanel.objectName())                    
                except Exception: # noqa: BLE001, S110
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    pass                         
                try:
                    Dict["workbenches"][workbenchName]["toolbars"] = StandardFunctions.remove_keys_with_values(Dict["workbenches"][workbenchName]["toolbars"], addedPanel.objectName())
                except Exception:                    
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    pass
        except:  # noqa: E722
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            pass  
        
        # Check the newPanels for empty panels
        for workbench in Dict["newPanels"]:
            for addedPanel in Dict["newPanels"][workbench]:
                if type(addedPanel) is list and len(addedPanel) == 0:
                    Dict["newPanels"][workbench] = StandardFunctions.remove_keys_with_values(Dict["newPanels"][workbenchName], addedPanel)
                    
        # Restore the tab order
        #
        # Get the original order
        WorkbenchOrderedList: list = Parameters.TAB_ORDER.split(",")
        # Go through the tabs
        for i in range(self.tabBar().count()):
            # Get the tabName (Workbench)
            tabName = self.tabBar().tabData(i)
            # Get the original index
            originalIndex = WorkbenchOrderedList.index(tabName) - 1
            # If the original index is not equal to the tab index, it has moved
            if i != originalIndex:
                # Move the tab to the original positions
                self.tabBar().moveTab(i, originalIndex)
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI: original index of {tabName} is {originalIndex} instead of {i}")
                   
        # Close the AddCommands dialog
        if self.AddCommandsDialog is not None:       
            try:     
                self.AddCommandsDialog.close()   
                # Close the dockwidget if there is one
                DockWidget = mw.findChild(QDockWidget, "AddCommands")
                if DockWidget is not None:
                    DockWidget.deleteLater()
            except Exception:
                pass
            
        # Set the tab visible or invisible based on checkstate        
        for i in range(self.tabBar().count()):
            workbenchName_tab = self.tabBar().tabData(i)
            
            if "workbenches" in Dict and  workbenchName_tab in Dict["workbenches"]:  # noqa: SIM102
                # Add the command if they don't exist
                Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["workbenches", workbenchName_tab, "Enabled"], True)
                if "Enabled" in Dict["workbenches"][workbenchName_tab]:  # noqa: SIM102
                    if self.tabBar().isTabEnabled(i):                        
                        # Set the state
                        Dict["workbenches"][workbenchName_tab]["Enabled"] = True
                        # Make sure to set the tab visible
                        self.tabBar().setTabVisible(i, True)  
                    else:
                        Dict["workbenches"][workbenchName_tab]["Enabled"] = False
                        # Make sure to set the tab hidden
                        self.tabBar().setTabEnabled(i, True)
                        self.tabBar().setTabVisible(i, False)
                # If enabled is not present, set the tab always visible
                else:
                    # Make sure to set the tab visible
                    self.tabBar().setTabVisible(i, True)       

        # Gui.updateGui()
        # Make sure that the tooltip has the correct color settings
        styleSheet = self.tabBar().styleSheet()
        self.tabBar().setStyleSheet(styleSheet + """\nQToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }""")
        
        # Print a message
        StandardFunctions.Print(translate("FreeCAD Ribbon", f"Ribbon UI: Changes are rolled back for {workbenchName}"))
                
        self.hideClassicToolbars()
        return
        
    def on_ButtonStyle_Clicked(self, panel: RibbonPanel, ButtonWidget: CustomControls, ButtonStyleWidget: ComboBoxAction):     
        # Get tabBar
        parent = panel.parent()
        count = 0
        while (count < 10):
            if type(parent) == RibbonNormalCategory or type(parent) == RibbonContextCategory:
                break
            else:
                parent = parent.parent()
        # Get the workbench name                    
        WorkBenchName = parent.objectName()
                                    
        # get the size to set
        Size = "small"
        if ButtonStyleWidget.currentText() == "Medium":
            Size = "medium"
        if ButtonStyleWidget.currentText() == "Large":
            Size = "large"

        # write the changes to the ribbonstruture file 
        property = {"size": Size}
        self.WriteButtonSettings(ButtonWidget, panel, property)
        
        # Create a new panel
        workbenchName = self.currentCategory().objectName()
        newPanel = self.CreatePanel(workbenchName, panel.objectName(), addPanel=False, Dict=self.workBenchDict, ignoreColumnLimit=True, showEnableControl=True, enableSeparator=True, ActivateButtons=True)
        # Add the panel to the list with long panels
        if newPanel.panelOptionButton().isVisible():
            self.longPanels.append(newPanel)
        
        # Replace the panel with the new panel
        self.currentCategory().replacePanel(panel, newPanel)
        # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
        self.setPanelProperties(newPanel)
        
        # Update the dict of the currentCategory with the new panel
        self.currentCategory()._panels[newPanel.objectName()] = newPanel
        
        # Close the old panel
        try:
            # if panel.objectName() == newPanel.objectName():
            panel.close()
        except Exception:
            pass
        
        # Check if there are other large or medium buttons
        LargeButtons = 0
        MediumButtons = 0
        SmallButtons = 0
        self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"] = 0
        self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"] = 0
        self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] = 0
        for panel in self.currentCategory().panels().values():
            for widget in panel.widgets():
                if type(widget) is CustomControls:
                    if widget.ButtonStyle is RibbonButtonStyle.Small:
                        SmallButtons = SmallButtons + 1
                    if widget.ButtonStyle is RibbonButtonStyle.Medium:
                        MediumButtons = MediumButtons + 1
                    if widget.ButtonStyle is RibbonButtonStyle.Large:
                        LargeButtons = LargeButtons + 1                
        if LargeButtons > 0:
            self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"] = 1
        if MediumButtons >= 2:  
            self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"] = 2
        if SmallButtons >= 3:
            self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] = 3
            
        # Correct the height of each panel
        for objPanel in self.currentCategory().panels().values():
            self.setPanelProperties(objPanel)

        # reset the ribbonheight
        self.currentCategory().setMinimumHeight(
            self.RibbonHeight - self.RibbonMinimalHeight - 3
        )
        self.currentCategory().setMaximumHeight(
            self.RibbonHeight - self.RibbonMinimalHeight - 3
        )
        # Make sure that the ribbon is completly unfolded.
        self.UnfoldRibbon()

        # Close the context menu
        self.contextMenu.close()
        return
        
    def on_TextState_Changed(self, panel: RibbonPanel, ButtonWidget: CustomControls, TextEnabled: bool):
        # If the widget has no text, show it with the correct width
        if TextEnabled is True:
            self.WriteButtonSettings(ButtonWidget, panel, {"textEnabled": TextEnabled})
        # if the widget has text, find its QTextEdit and hide it. Update the width
        if TextEnabled is False:           
            self.WriteButtonSettings(ButtonWidget, panel, {"textEnabled": TextEnabled})
        
         # Create a new panel
        workbenchName = self.currentCategory().objectName()        
        newPanel = self.CreatePanel(workbenchName, panel.objectName(), addPanel=False, Dict=self.workBenchDict, ignoreColumnLimit=True, showEnableControl=True, enableSeparator=True, ActivateButtons=True)
        # Add the panel to the list with long panels
        if newPanel.panelOptionButton().isVisible():
            self.longPanels.append(newPanel)
                
        # Replace the panel with the new panel
        self.currentCategory().replacePanel(panel, newPanel)
        # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
        self.setPanelProperties(newPanel)

        # Update the dict of the currentCategory with the new panel
        self.currentCategory()._panels[newPanel.objectName()] = newPanel
        
        # Close the old panel
        panel.close()
        
        # Close the context menu
        self.contextMenu.close() 
        return
    
    def on_ClearToolBar_QC_Clicked(self):
        # Remove the buttons from the quickaccess toolbar
        for child in self.quickAccessToolBar().findChildren(QToolButton):
            if type(child) is QuickAccessSeparator or type(child) is QuickAccessToolButton or type(child) is DragTargetIndicator:
                child.deleteLater()
        self.quickAccessToolBar().setMinimumWidth(self.applicationOptionButton().width())
        self.workBenchDict["quickAccessCommands"].clear()
        return
    
    def on_AddSeparator_QC_Clicked(self, ButtonWidget: QuickAccessToolButton, Side = "left"):
        """Adds a separator to the quickaccess toolbar
        Args:
            ButtonWidget (QuickAccessToolButton): The button were the separator must be placed next to.
            Side (str, optional): "left" or "right". Defaults to "".
        """  
        # Get the before action
        action = None
        beforeAction = None
        index = 0
        # If the separator must be placed on the left, get the action that is belongs to the button widget
        # And set the index for updating the dict.
        for i in range(1, len(self.quickAccessToolBar().actions())):
            action = self.quickAccessToolBar().actions()[i]
            # If the objectnames are equal, set the before action
            # and set the index to the index of the buttonwidget
            if ButtonWidget.objectName() == action.defaultWidget().objectName():
                beforeAction = action
                index = self.workBenchDict["quickAccessCommands"].index(action.defaultWidget().objectName())
                
                prevAction = self.quickAccessToolBar().actions()[i-1]
                if "separator" in prevAction.defaultWidget().objectName():
                        StandardFunctions.Print("Ribbon UI: There is already a separator")
                        return
                break
        # If the separator must be placed on the right, get the action that is belongs to the widget right from the button widget
        # And set the index for updating the dict.
        if Side != "left" :
            for i in range(1, len(self.quickAccessToolBar().actions())):
                action = self.quickAccessToolBar().actions()[i]
                # prevent from adding a separator to the end
                if i + 3 > len(self.quickAccessToolBar().actions()):                             
                    return 
                # If the objectnames are equal, set the before action to the next action
                # and set the index to the index of the buttonwidget + 1
                if ButtonWidget.objectName() == action.defaultWidget().objectName():
                    beforeAction = self.quickAccessToolBar().actions()[i+1]
                    index = self.workBenchDict["quickAccessCommands"].index(ButtonWidget.objectName()) + 1
                    
                    if "separator" in beforeAction.defaultWidget().objectName():
                        StandardFunctions.Print("Ribbon UI: There is already a separator")
                        return
                    break   
        
        # If there is an action, continue
        if beforeAction is not None:
            counter = 0
            # Count the separators already present
            for item in self.workBenchDict["quickAccessCommands"]:
                if "separator" in item:
                    counter = counter + 1
            
            # Create the separator
            separator = QuickAccessSeparator(self.quickAccessToolBar())
            separator.setObjectName(f"separator_{counter+1}")
            separator.setFixedSize(12, ButtonWidget.height())
            
            # Add the separator to the quicktoolbar
            self._titleWidget._quickAccessToolBar.insertWidget(beforeAction, separator)
            self.quickAccessToolBar().setMinimumWidth(self.quickAccessToolBar().width() + 12 + 1)
            
            # Update the quickAccessCommands list
            self.workBenchDict["quickAccessCommands"].insert(index, separator.objectName())
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI: New order for the quickaccess toolbar is: \n{self.workBenchDict['quickAccessCommands']}")
        return        
    
    def on_RemoveSeparator_QC_Clicked(self, separator: QuickAccessSeparator):
        # Get the before action
        beforeAction = None
        index = 0
        for i in range(len(self.quickAccessToolBar().actions())):
            action = self.quickAccessToolBar().actions()[i]
            index = i-1
            if separator.objectName() in action.defaultWidget().objectName():
                beforeAction = action
                break
        
        if beforeAction is not None:
            # remove the separator from the toolbar
            self.quickAccessToolBar().removeAction(beforeAction)
            separator.deleteLater()
            self.quickAccessToolBar().setMinimumWidth(self.quickAccessToolBar().width() - 12 - 1)
                    
        # Update the quickAccessCommands list
        self.workBenchDict["quickAccessCommands"].pop(index)
        return
    
    def on_AddSeparator_Clicked(self, panel: RibbonPanel, ButtonWidget: CustomControls, Side = "left"):
        # Get the workbench name and the panel name
        workbenchName = self.currentCategory().objectName()
        panelName = panel.objectName()
        # Declare an order list
        OrderList = []
        # Copy the workbench dict
        Dict = self.workBenchDict
        # Get the order of toolbars
        if "workbenches" in Dict:
            if workbenchName in Dict["workbenches"]:
                if panelName in Dict["workbenches"][workbenchName]["toolbars"]:
                    if "order" in Dict["workbenches"][workbenchName]["toolbars"][panelName]:
                        OrderList: list = Dict["workbenches"][workbenchName]["toolbars"][panelName]["order"]
        
        # if the orderlist is not empty, you may add a separator.
        # An empty list, results in the separator at the start of the panel                        
        if len(OrderList) > 0:
            index = None
            # Get the command name and its index in the list
            CommandName = ButtonWidget.findChild(QToolButton).defaultAction().data()
            if CommandName in OrderList:
                index = OrderList.index(CommandName)
            else:
                StandardFunctions.Mbox(translate("FreeCAD Ribbon", "The command is not present in the Ribbon Layout.\n Close the customize enviroment to update the layout file and try again."), "",'Warning',)
            
            # Add the separator either let or right
            if index is not None:                
                if Side == "left" :
                    # If there is already a separator return
                    if index > 0 and "_separator_" in OrderList[index - 1]:
                        StandardFunctions.Print("Ribbon UI: There is already a separator")
                        return
                    if index > 0:
                        OrderList.insert(index, f"{index}_separator_{workbenchName}")
                else:
                    if index < len(OrderList)-1 and "_separator_" in OrderList[index + 1]:
                        StandardFunctions.Print("Ribbon UI: There is already a separator")
                        return
                    if index < len(OrderList)-1:
                        OrderList.insert(index+1, f"{index+1}_separator_{workbenchName}")
            
            # Set the orderlist in the dict and update the workbench dict
            Dict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["order"] = OrderList
            self.workBenchDict.update(Dict)
       
            # Create a new panel
            workbenchName = self.currentCategory().objectName()
            newPanel = self.CreatePanel(workbenchName, panel.objectName(), addPanel=False, Dict=self.workBenchDict,  ignoreColumnLimit=True, showEnableControl=True, enableSeparator=True, ActivateButtons=True)
            # Add the panel to the list with long panels
            if newPanel.panelOptionButton().isVisible():
                self.longPanels.append(newPanel)

            # Replace the panel with the new panel
            self.currentCategory().replacePanel(panel, newPanel)
            # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
            self.setPanelProperties(newPanel)
            
            # Update the dict of the currentCategory with the new panel
            self.currentCategory()._panels[newPanel.objectName()] = newPanel
            
            # Close the old panel
            panel.close()
            
            # Close the context menu
            self.contextMenu.close()
        return
            
    def on_RemoveSeparator_Clicked(self, panel: RibbonPanel, separator: CustomSeparator):
        # Get the workbench hame and the panel name
        workbenchName = self.currentCategory().objectName()
        panelName = panel.objectName()
        # Declare an order list
        OrderList = []
        # Copy the workbench dict
        Dict = self.workBenchDict.copy()
        # Get the order of toolbars
        if "workbenches" in Dict:
            if workbenchName in Dict["workbenches"]:
                if panelName in Dict["workbenches"][workbenchName]["toolbars"]:
                    if "order" in Dict["workbenches"][workbenchName]["toolbars"][panelName]:
                        OrderList: list = Dict["workbenches"][workbenchName]["toolbars"][panelName]["order"]
        
        # if the orderlist is not empty, you can remove a separator.
        if len(OrderList) > 0:
            # Get the index of the separator and remove it from the list
            index = OrderList.index(separator.objectName())
            OrderList.pop(index)
            
            # Set the orderlist in the dict and update the workbench dict
            Dict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["order"] = OrderList 
            self.workBenchDict.update(Dict)
            
            # Create a new panel
            workbenchName = self.currentCategory().objectName()
            newPanel = self.CreatePanel(workbenchName, panel.objectName(), addPanel=False, Dict=self.workBenchDict, ignoreColumnLimit=True, showEnableControl=True, enableSeparator=True, ActivateButtons=True)
            # Add the panel to the list with long panels
            if newPanel.panelOptionButton().isVisible():
                self.longPanels.append(newPanel)
            
            # Replace the panel with the new panel
            self.currentCategory().replacePanel(panel, newPanel)
            # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
            self.setPanelProperties(newPanel)
            
            # Close the old panel
            panel.close()
            
            # Close the context menu
            self.contextMenu.close()

    def on_ButtonLabel_Changing(self, panel: RibbonPanel, ButtonWidget: QToolButton, widgetAction):
        # widgetAction.setClearButtonEnabled(True)
        Text = widgetAction.text()
        if len(Text.split("\n")) > 2:
            Text_1 = Text.split(("\n"), 1)[0]
            Text_2 = Text.split(("\n"), 1)[1].replace("\n", " ")
            Text = Text_1 + "\n" + Text_2
        # If the text is empty, restore the original name
        if Text == "":
            CommandName = ""
            for child in ButtonWidget.children():
                if (
                    type(child) is QToolButton
                    and child.objectName() == "CommandButton"
                ):
                    CommandName = child.defaultAction().data()
                    Text = CommandInfoCorrections(CommandName)["menuText"].replace("&", "")
                    widgetAction.setPlaceholderText(Text)
                
        # write the changes to the ribbonstructure file
        property = {"text": Text}
        self.WriteButtonSettings(ButtonWidget, panel, property)
        
        # Set the text also in the label widget
        LabelWidget: QLabel = ButtonWidget.findChild(QLabel)
        # Make sure that the label does not resizes during typing
        LabelWidget.setFixedSize(LabelWidget.size())
        # Set the text
        LabelWidget.setText(Text)        
        return

    def on_PanelTitle_Changing(self, event, panel: RibbonPanel, widgetAction: CustomWidgets.LineEditAction):
        # Get the workbench name and the panel name
        workbenchName = self.currentCategory().objectName()
        panelName = panel.objectName()
        widgetAction.setClearButtonEnabled(True)
        
        Text = event
        # If the text is empty, restore the original name
        if Text == "":
            Text = self.ReturnPanelTitle(panel, self.workBenchDict, filterOnly=True)
            widgetAction.setPlaceholderText(Text)

        # Create an entry in the dict if there isn't one
        Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panelName, "title"])
        self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["title"] = Text
        # Set the panel title
        panel.setTitle(Text)
        return
    
    def CloseContextMenu(self, Action):
        self.contextMenu.close()
        Action.clearEditText()
        return
    
    def on_AddToGroup_Clicked(self, workbenchName, GroupName = "", Dict = ribbonStructure):
        if GroupName == "" or GroupName is None:
            return Dict
        
        # Create an entry in the dict if there isn't one
        Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["tabGroups", GroupName])
        
        if "tabGroups" in Dict and GroupName in Dict["tabGroups"]:
            if type(Dict["tabGroups"][GroupName]) is list and workbenchName not in Dict["tabGroups"][GroupName]:           
                Dict["tabGroups"][GroupName].append(workbenchName)
            if type(Dict["tabGroups"][GroupName]) is not list: 
                Dict["tabGroups"][GroupName] = [workbenchName]

        IsInList = False
        for i in range(self.ComboBox.count()):
            if self.ComboBox.itemText(i) == GroupName:
                IsInList = True
        if IsInList is False:
            self.ComboBox.addItem(GroupName)
        self.ComboBox.show()
        
        # Hide the tab
        self.on_Group_Changed(self.ComboBox.currentText())  
        return Dict
    
    def on_RemoveFromGroup_Clicked(self, workbenchName, GroupName, Dict = ribbonStructure):
        # Get the current group
        if GroupName == translate("FreeCAD Ribbon", "All"):
            return
        
        if "tabGroups" in Dict and GroupName in Dict["tabGroups"]:  # noqa: SIM102            
            if type(Dict["tabGroups"][GroupName]) is list and workbenchName in Dict["tabGroups"][GroupName]:
                groupList: list = Dict["tabGroups"][GroupName]                
                groupList.remove(workbenchName)
                Dict["tabGroups"][GroupName] = groupList

        return Dict
    
    def on_Group_Changed(self, GroupName):                
        # Check if the group is in the ribbonStructure
        if "tabGroups" in self.ribbonStructure and GroupName in self.ribbonStructure["tabGroups"]:  # noqa: SIM102
            if GroupName in self.ribbonStructure["tabGroups"]:                
                # Go through all the tabs
                for i in range(self.tabBar().count()):
                    workbenchName = self.tabBar().tabData(i)
                    DisabledWB = False
                    # Check if the tab is not disabled by the user
                    if "workbenches" in self.ribbonStructure and workbenchName in self.ribbonStructure["workbenches"]:
                        if "Enabled" in self.ribbonStructure["workbenches"][workbenchName] and self.ribbonStructure["workbenches"][workbenchName]["Enabled"] is False:
                            self.tabBar().setTabEnabled(i, False)
                            self.tabBar().setTabVisible(i, False)
                            DisabledWB = True
                    # If the tab is not enabled, check if it is in the group                
                    if DisabledWB is False:
                        # Go through the tabs. Hide when the workbench tab is not in the list.
                        # Get the list of workbenches in this group
                        workBenchList = self.ribbonStructure["tabGroups"][GroupName]
                        if workbenchName not in workBenchList:
                            self.tabBar().setTabEnabled(i, False)
                            self.tabBar().setTabVisible(i, False)
                        else:
                            self.tabBar().setTabVisible(i, True)
                            self.tabBar().setTabEnabled(i, True)
                
                # Update the parameter
                Parameters_Ribbon.Settings.SetStringSetting("CurrentTabGroup", GroupName)
                
                self.onWbActivated(UpdatePanels=False)     
                
        return
    
    def on_Group_Delete_Clicked(self, GroupName, Dict = ribbonStructure):        
        if "tabGroups" in Dict and GroupName in Dict["tabGroups"]:
            ModifiedDict = StandardFunctions.remove_keys_with_values(Dict["tabGroups"], GroupName)
            Dict["tabGroups"] = ModifiedDict

            # Writing to ribbonStructure.json
            JsonFile = Parameters.RIBBON_STRUCTURE_JSON
            with open(JsonFile, "w") as outfile:
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI: {GroupName} deleted from tabgroups")
                json.dump(Dict, outfile, indent=4)

        return Dict
    
    # Function to create an action for the tabs
    def createAction_Tabs(self, WorkbenchName, parent, Dict = ribbonStructure):
        Workbench = Gui.getWorkbench(WorkbenchName)
        workbenchText = Workbench.MenuText
        
        Standard_Functions_Ribbon.add_keys_nested_dict(Dict, "tabGroups", "All")
        if WorkbenchName not in self.ribbonStructure["tabGroups"]["All"]:
            self.ribbonStructure["tabGroups"]["All"].append(WorkbenchName)

        # Define a checkbox
         # Define a checkbox
        Action = QWidgetAction(parent)     
        Action.setObjectName("Show_" + workbenchText + "_tab")
        button = QCheckBox()
        button.setObjectName("Show_" + workbenchText + "_tab")
        button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))
        Font = QFont()
        Font.setPixelSize(Parameters.FONTSIZE_MENUS)
        button.setFont(Font)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        button.setText(workbenchText)

        # Set the checkbox enabled based on the entry in workbenches
        if "workbenches" in Dict and WorkbenchName in Dict["workbenches"]:  # noqa: SIM102
            # If enabled is present, set the checkbox accordingly
            if "Enabled" in Dict["workbenches"][WorkbenchName]:  # noqa: SIM102
                # if type(Dict["workbenches"][tabData]["Enabled"]) is bool:
                button.setChecked(bool(Dict["workbenches"][WorkbenchName]["Enabled"]))
            # If enabled is not present, set the checkbox checked by default
            if "Enabled" not in Dict["workbenches"][WorkbenchName]:  # noqa: SIM102
                # Add the command if they don't exist
                Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["workbenches", WorkbenchName, "Enabled"], True)
                # Write the state to the dict
                Dict["workbenches"][WorkbenchName]["Enabled"] = True
                button.setChecked(True)
                     
        # Connect the action
        button.clicked.connect(lambda x: self.HandleTab(WorkbenchName, x))
        # Add the widget to the widget  
        Action.setDefaultWidget(button)    
        return Action
    
    def HandleTab(self, workbenchName, Checked = False, Dict: dict = {}):   
        if bool(Dict) is False:
            Dict = self.ribbonStructure
        if self.CustomizeEnabled: 
            Dict = self.workBenchDict    
        for i in range(self.tabBar().count()):
            tabData = self.tabBar().tabData(i)
                        
            if tabData == workbenchName:
                # Add the command if they don't exist
                Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["workbenches", workbenchName, "Enabled"], True)
                # Write the state to the dict
                Dict["workbenches"][tabData]["Enabled"] = Checked
                # Enable or disable the tab
                self.tabBar().setTabEnabled(i, Checked)
                if not self.tabBar().isTabEnabled(i):
                    # Change the text color
                    self.tabBar().setStyleSheet(
                        "QTabBar::tab:disabled {color: "
                        + mw.palette().color(mw.palette().ColorGroup.Disabled, mw.palette().ColorRole.Text).name()
                        + ";}QTabBar::tab:enabled {color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("FontColor")
                        + ";}"
                    )
                    if not self.CustomizeEnabled:
                        # Make sure to set the tab hidden
                        self.tabBar().setTabVisible(i, False)
                    self.tabBar().update()
                else:
                    self.tabBar().setTabTextColor(i, StyleMapping_Ribbon.ReturnStyleItem("FontColor"))
                    if not self.CustomizeEnabled:
                        # Make sure to set the tab visible
                        self.tabBar().setTabVisible(i, True)
                        
                GroupName: QComboBox = self._titleWidget.findChild(QComboBox, "GroupBox").currentText()
                if "tabGroups" in self.ribbonStructure and GroupName in self.ribbonStructure["tabGroups"] and GroupName != "All":
                    if self.tabBar().isTabVisible(i) is False:
                        if workbenchName in self.ribbonStructure["tabGroups"][GroupName]:
                            self.ribbonStructure["tabGroups"][GroupName].remove(workbenchName)
                    if self.tabBar().isTabVisible(i) and workbenchName not in self.ribbonStructure["tabGroups"][GroupName]:
                        self.ribbonStructure["tabGroups"][GroupName].append(workbenchName)
                
                if not self.CustomizeEnabled:        
                    # Writing to ribbonStructure.json
                    JsonFile = Parameters.RIBBON_STRUCTURE_JSON
                    with open(JsonFile, "w") as outfile:
                        json.dump(Dict, outfile, indent=4)
                break                 
        return
    
    # endregion

    # region - drag drop event functions
    #
    # Drag indicators
    dragIndicator_Buttons = DragTargetIndicator(orientation="top", margins=0)
    dragIndicator_Panels = DragTargetIndicator(orientation="right")
    dragIndicator_QuickAccess = DragTargetIndicator(orientation="right")
    #
    # QuickAccess
    dragAction_QuickAccess = None
    DropIndex_QuickAccess = None
    #
    # General
    position = None
    spaceWidget_Left = RibbonToolButton()
    spaceWidget_Right = RibbonToolButton()
    target = None
    targetPanel = None
    StartPositionDrag = None
    SuspendBuildPanels = False
    #
    # AddCommands
    dropPanel = None
    dropPanelName = ""
    AddCommand_ActionData = ""
    AddCommand_Icon = None
    AddCommand_Text = ""
    
    def dragEnterEvent(self, event: QDragEnterEvent):  
        if self.CustomizeEnabled is True:
            if self.dragIndicator_QuickAccess is None:
                self.dragIndicator_QuickAccess = DragTargetIndicator(orientation="right")
                
            color = tuple(int(StyleMapping_Ribbon.ReturnStyleItem("FontColor").replace("#", "")[i:i+2], 16)  for i in (0, 2, 4))
            for i in range(self.tabBar().count()):
                self.tabBar().setTabTextColor(i, QColor.fromRgb(color[0], color[1], color[2]))
            
            # Get the widget from the source
            widget = event.source()                          
                
            # Store the position were the drag is started
            if self.StartPositionDrag is None:
                self.StartPositionDrag = [event.pos(), widget.rect()]
            
            count = 0
            parent = widget.parent()
            panel = RibbonPanel()
            while (count < 100):
                try:
                    try:    
                        parent.setAcceptDrop(True)
                    except Exception:
                        pass
                    parent = parent.parent()
                    panel.setAcceptDrops(True)
                    if type(parent) is RibbonPanel:
                        panel = parent                        
                        break
                    count = count + 1
                except Exception:
                    break
            
            # Check if there are more than one buttons. If not there is no point to drag and exit
            if len(panel.widgets()) <= 2 and type(widget) is not RibbonPanel and panel.findChild(QWidget, "ExtraSpacer") is not None:
                event.ignore()
            else:
                # self.dropPanel = panel
                event.accept()
        return True
                       
    def dragLeaveEvent(self, event: QDragLeaveEvent):
        if self.CustomizeEnabled is True:
            # Hide the drag indicator when you leave the drag area
            self.dragIndicator_Buttons.close()
            self.dragIndicator_Panels.close()
            self.dragIndicator_QuickAccess.close()
            self.target = None
            self.targetPanel = None
            # self.dropPanelName = None
            self.SuspendBuildPanels = False
            
            # Enable all buttons, so you can access them with a right click
            self.actionList = []        
        return
     
    def dragMoveEvent(self, event: QDragMoveEvent):
        if self.CustomizeEnabled is True:
            widget = event.source()
            
            if type(widget) is RibbonNormalCategory:            
                self.SuspendBuildPanels = True
                # Get the relative position of the cursor
                point = QPoint(event.pos().x(), event.pos().y())
                point = self.tabBar().mapTo(self.tabBar() ,point)
                
                # Go through the categories
                for name, category in self.categories().items():       
                    # Get the index of the category and its tab rect                                 
                    index = self.tabBar().indexOf(name)
                    rect: QRect = self.tabBar().tabRect(index)

                    # Get the top left and top right corner of the tab
                    TL = self.tabBar().mapTo(self.tabBar() ,rect.topLeft())
                    TR = self.tabBar().mapTo(self.tabBar() ,rect.topRight())
                    
                    # If the cursor is between the left x coordinate and right x coordinate of the tab,
                    # Move the tab to the new index
                    if point.x() > TL.x() and point.x() < TR.x():
                        self.tabBar().moveTab(self._currentTabIndex, index)                        
                        break
                self.tabBar().setStyleSheet(
                    "QTabBar::tab {color: "
                    + StyleMapping_Ribbon.ReturnStyleItem("FontColor")
                    + ";}"
                )
                
             # If you drag and drop a new command, you actually dragging the complete QListWidget
            if type(widget) is QListWidget:
                position = event.pos()
                # If the position is within a panel, store the panel name
                for panelName, panel in self.currentCategory().panels().items():
                    try:
                        panelPos = panel.pos()
                        xMin = panelPos.x()
                        xMax = xMin + panel.rect().width()
                        
                        if position.x() >= xMin and position.x() < xMax:
                            if self.dropPanelName == "" or self.dropPanelName != panelName:
                                self.dropPanelName = panelName
                            # self.dropPanel = panel
                    except Exception:
                        pass

            # If the widget is not a panel, continue here
            if type(widget) is not RibbonPanel  and type(widget) is not QListWidget:
                count = 0
                while (count < 10):                    
                    if type(widget) is CustomControls:
                        break
                    if type(widget) is QuickAccessToolButton:
                        break
                    if type(widget) is CustomSeparator:
                        break
                    if type(widget) is QuickAccessSeparator:
                        break
                    else:
                        if widget is not None:
                            widget = widget.parent()
                    count = count + 1

                # Get the panel
                panel = RibbonPanel()
                QuickAccessToolBar = QToolBar()
                count = 0
                parent = None
                if widget is not None:
                    parent = widget.parent()
                    while (count < 10):
                        if type(parent) is RibbonPanel:
                            panel = parent
                            break
                        if type(parent) is QToolBar:
                            QuickAccessToolBar = parent
                            break
                        else:
                            parent = parent.parent()
                        count = count + 1
                        
                if type(parent) is RibbonPanel:
                    gridLayout: QGridLayout = panel._actionsLayout
                    position = None
                    # Find the correct location of the drop target, so we can move it there.
                    position: object= self.find_drop_location(event)
                    if position is None:
                        return
                    # If the widget is a separator or the extra widget for large buttons, skip it
                    if type(position[3].children()[1]) is CustomSeparator or position[3].children()[1].objectName() == "ExtraSpacer" or type(position[3].children()[1]) is RibbonApplicationButton:
                        return

                    # Inserting moves the item if its already in the layout.
                    rowSpan = position[2]
                    try:
                        widgetHoveredOver = gridLayout.itemAtPosition(position[0], position[1]).widget().findChild(CustomControls)
                        self.target = position
                        try:
                            Button = self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=widgetHoveredOver)
                            self.target = [position[0], position[1], Button]
                        except Exception:
                            pass
                                    
                        if position[0] == 0:
                            self.dragIndicator_Buttons._orientation = "left"
                        else:
                            self.dragIndicator_Buttons._orientation = "top"
                        # Add the drag indicator
                        gridLayout.addWidget(
                            self.dragIndicator_Buttons, position[0], position[1], rowSpan, 1
                        )
                                                            
                        # When you hide the source, the dragged widget disapears from the panel.
                        # For now It is left in, to keep the panel at the same size.
                        # e.source().hide()
                        # Show the target.
                        self.dragIndicator_Buttons.show()
                    except Exception:
                        pass

                if type(parent) is QToolBar and parent.objectName() == "quickAccessToolBar":
                    # Get the relative position of the cursor
                    point = QPoint(event.pos().x(), event.pos().y())
                    buttonPos = QuickAccessToolBar.mapTo(QuickAccessToolBar ,point)
                    # Get the button
                    Button = QuickAccessToolBar.childAt(buttonPos)
                    # Get the action before which the drag indicator has to be placed
                    beforeAction = QuickAccessToolBar.actionAt(buttonPos)
                                        
                    if Button is None:
                        return
                                            
                    if beforeAction is not None and Button is not None:
                        if type(Button) is QuickAccessToolButton or type(Button) is QToolButton or type(Button) is QuickAccessSeparator:
                            # Store the beforeAction globally
                            self.dropWidget_QuickAccess = beforeAction                            
                            # Store the index of the current beforeAction. This is needed for the drop function to save the order
                            self.DropIndex_QuickAccess = QuickAccessToolBar.actions().index(beforeAction)
                            # If the button is an Target indicator or is None, remove it.
                            if type(Button) is DragTargetIndicator:
                                QuickAccessToolBar.removeAction(self.dragAction_QuickAccess)
                                return
                                
                            # If the button is an quickaccessbutton, show a drag indicator in the quickaccess toolbar
                            dragIndicator = self.dragIndicator_QuickAccess
                            if self.dragAction_QuickAccess is None:
                                self.dragAction_QuickAccess = QuickAccessToolBar.insertWidget(beforeAction, dragIndicator)
                                dragIndicator.show()                        
                            else:
                                QuickAccessToolBar.insertAction(beforeAction, self.dragAction_QuickAccess)
                                self.dragAction_QuickAccess.setVisible(True)
                            self.dragAction_QuickAccess.setObjectName(Button.objectName())
                                                
                    # # If the beforeAction is None, you are at the end of the QuickAccess Toolbar
                    # if len(QuickAccessToolBar.actions()) + 1 == self.DropIndex_QuickAccess:
                    #     dragIndicator = self.dragIndicator_QuickAccess
                    #     self.dragIndicator_QuickAccess_Action = QuickAccessToolBar.addWidget(dragIndicator)
                    #     self.dragIndicator_QuickAccess_Action.setVisible(True)
                                        
            if type(widget) is RibbonPanel:
                position: object= self.find_drop_location(event)
                try:                     
                    self.currentCategory().insertWidget(self.dragIndicator_Panels, position[0])
                    self.dragIndicator_Panels.show()
                except Exception:
                    pass            
            event.acceptProposedAction()
            event.setAccepted(True)
            event.accept()
        return True
  
    def dropEvent(self, event:QDropEvent=None, widget = None):   
        # Get the widget
        if widget is None:
            widget = event.source()
        if widget is None:
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print("Ribbon UI: DropEvent exited because widget is None")
            return
        
        # Reset the suspendBuildPanels parameter
        if type(widget) is RibbonNormalCategory:
            self.SuspendBuildPanels = False
            self.buildPanels(self.workBenchDict)
            color = tuple(int(StyleMapping_Ribbon.ReturnStyleItem("FontColor").replace("#", "")[i:i+2], 16)  for i in (0, 2, 4))
            for i in range(self.tabBar().count()):
                self.tabBar().setTabTextColor(i, QColor.fromRgb(color[0], color[1], color[2]))
            return
        
        # Define a parent
        parent = widget.parent()

        # Get the current category
        currentCategory = self.currentCategory()
        workbenchName = self.currentCategory().objectName()

        # Add a new button by drag & drop
        #
        # If you drag and drop a new command, you actually dragging the complete QListWidget with the sekected item as current item
        if type(widget) is QListWidget:
            # Add buttons to panels
            if self.quickAccessToolBar().underMouse() is False:
                try:
                    # Set the default size depending on the max size of the button
                    Size = "small"
                    if self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"]  == 2 and self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"] == 0 and self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] < 3:
                        Size = "medium"
                    if self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"]  <= 2 and self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"] == 1 and self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] < 3:
                        Size = "medium"
                    if self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"]  == 0 and self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"] == 1 and self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] < 3:
                        Size = "large"

                    for panelName, panel in currentCategory.panels().items():
                        # If the panelName is equal to the panel name on which the command is dropped, continue.                    
                        if self.dropPanelName != "" and panelName != "" and panelName == self.dropPanelName and panel not in self.RemovedPanels:
                            # Get the command to be added
                            ExtraCommand = widget.currentItem().data(Qt.ItemDataRole.UserRole)
                            # If the command is part of a dropdown, get the actual command name
                            if len(ExtraCommand.split(", ")) > 1 and ExtraCommand.split(", ")[1].isdigit():
                                Command = Gui.Command.get(ExtraCommand.split(", ")[0])
                                if Command is not None:
                                    i = int(ExtraCommand.split(", ")[1])
                                    action = Command.getAction()[i]
                                    ExtraCommand = action.objectName()
                                
                            # Define a holder for the Menu Text
                            MenuText = ""
                            CommandWB = ""
                            for CommandItem in self.List_Commands:
                                if CommandItem[0] == ExtraCommand:
                                    MenuText = CommandItem[4]
                                    CommandWB = CommandItem[3]
                                    # Activate the workbench. This is needed because when not loaded, the command won't be saved
                                    try:
                                        def ActivateWB():                                            
                                            workbench = Gui.getWorkbench(CommandWB)
                                            while hasattr(workbench, "__Workbench__") is False:
                                                Gui.activateWorkbench(CommandWB)
                                        ActivateWB() 
                                    except Exception:
                                        pass
                            # # Activate workbench for the current tab again
                            Gui.activateWorkbench(workbenchName)
                            # Update the MenuText incase it is a custom dropdown button
                            if ExtraCommand.endswith("_ddb"):
                                MenuText = ExtraCommand.replace("_ddb", "")
                                                
                            # Get the workbench name and the panel name                  
                            title = panel.objectName()
                            workbenchName = self.currentCategory().objectName()
                            
                            # Get the order list, if there isn't one, create it
                            StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panel.objectName()], endEmpty=True)
                            OrderList = []            
                            if panel.objectName() in self.workBenchDict["workbenches"][workbenchName]["toolbars"]:
                                if "order" in self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]:
                                    OrderList = self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["order"]
                                else:
                                    self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["order"] = OrderList

                            # Add the extra command to the order list
                            if not ExtraCommand in OrderList:
                                OrderList.append(ExtraCommand)

                            self.workBenchDict["workbenches"][workbenchName]["toolbars"][title]["order"] = OrderList
                            # Add the command to the panel in the dict
                            Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panel.objectName(), "commands", ExtraCommand, "size"])
                            Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panel.objectName(), "commands", ExtraCommand, "text"])
                            Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panel.objectName(), "commands", ExtraCommand, "icon"])
                            Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", panel.objectName(), "commands", ExtraCommand, "IsExtra"])
                            self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["commands"][ExtraCommand]["IsExtra"] = True
                            self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["commands"][ExtraCommand]["size"] = Size
                            self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["commands"][ExtraCommand]["text"] = MenuText
                            self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["commands"][ExtraCommand]["icon"] = ""

                            # Get the name from  current workbench
                            workbenchName = self.currentCategory().objectName()
                            # Create a new panel with the extra command
                            newPanel = self.CreatePanel(workbenchName, panel.objectName(), addPanel=False, Dict=self.workBenchDict, UpdateDict=False, ignoreColumnLimit=True,showEnableControl=True, enableSeparator=True, ExtraCommand=ExtraCommand, ActivateButtons=True)
                                                                             
                            # Add the panel to the list with long panels
                            if newPanel is not None:
                                if newPanel.panelOptionButton().isVisible():
                                    self.longPanels.append(newPanel)
                                                        
                                # Replace the panel with the new panel
                                self.currentCategory().replacePanel(panel, newPanel)
                                
                                # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
                                self.setPanelProperties(newPanel)
                                
                                # Update the dict of the currentCategory with the new panel
                                self.currentCategory().panels()[panel.objectName()] = newPanel
                                
                                # Accept the event
                                if event is not None:
                                    event.accept()
                                    
                                # Close the old panel
                                panel.close()     
                                
                                # if the panel is a global panel, update it for all workbenches that are already loaded
                                #
                                # Update the workingdict first
                                if ("newPanels" in self.workBenchDict 
                                    and "IsGlobal" in self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]
                                    and self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["IsGlobal"] is False
                                ):
                                    StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["newPanels", workbenchName, title], default=[])
                                    cmdList = []
                                    cmdList.append([ExtraCommand, CommandWB])
                                    self.workBenchDict["newPanels"][workbenchName][title] = cmdList
                                if ("newPanels" in self.workBenchDict 
                                    and "IsGlobal" in self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]
                                    and self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["IsGlobal"] is True
                                ):
                                    StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["newPanels", "Global", title], default=[])
                                    cmdList = []
                                    cmdList.append([ExtraCommand, CommandWB])
                                    self.workBenchDict["newPanels"]["Global"][title] = cmdList
                                    # Add the command to the panel in the dict
                                    for workbenchName_2 in self.workBenchDict["workbenches"]:
                                        Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName_2, "toolbars", panel.objectName(), "commands", ExtraCommand, "size"], endEmpty=True)
                                        Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName_2, "toolbars", panel.objectName(), "commands", ExtraCommand, "text"], endEmpty=True)
                                        Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName_2, "toolbars", panel.objectName(), "commands", ExtraCommand, "icon"], endEmpty=True)
                                        Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName_2, "toolbars", panel.objectName(), "commands", ExtraCommand, "IsExtra"], endEmpty=True)
                                        self.workBenchDict["workbenches"][workbenchName_2]["toolbars"][panel.objectName()]["commands"][ExtraCommand]["IsExtra"] = True
                                        self.workBenchDict["workbenches"][workbenchName_2]["toolbars"][panel.objectName()]["commands"][ExtraCommand]["size"] = Size
                                        self.workBenchDict["workbenches"][workbenchName_2]["toolbars"][panel.objectName()]["commands"][ExtraCommand]["text"] = MenuText
                                        self.workBenchDict["workbenches"][workbenchName_2]["toolbars"][panel.objectName()]["commands"][ExtraCommand]["icon"] = ""
                                        Standard_Functions_Ribbon.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName_2, "toolbars", panel.objectName(), "IsGlobal"], endEmpty=True)
                                        self.workBenchDict["workbenches"][workbenchName_2]["toolbars"][panel.objectName()]["IsGlobal"] = True

                                    # Update the other tabs
                                    for CategoryName, Category in self.categories().items():
                                        if Category.objectName() in self.isWbLoaded and len(Category.panels().keys()) > 0 and title in Category.panels().keys() and Category.title() != self.currentCategory().title():
                                            objPanel = Category.panel(title)
                                            # Create a new panel with the extra command
                                            newPanel = self.CreatePanel(Category.objectName(), title, addPanel=False, Dict=self.workBenchDict, UpdateDict=False, ignoreColumnLimit=True,showEnableControl=True, enableSeparator=True, ExtraCommand=ExtraCommand, ActivateButtons=True)                              
                                            # Replace the old panel with the new panel
                                            Category.replacePanel(objPanel, newPanel)
                                            Category.panels()[title] = newPanel
                                            # Close the old panel
                                            objPanel.close()
                                            # Print a message
                                            StandardFunctions.Print(translate( "FreeCAD Ribbon", f"RibbonUI: {title} is updated for {CategoryName}"))
                                    
                                # Clear the variables                                                                                                
                                self.dropPanelName = ""
                                if self.dropPanel is not None:
                                    self.dropPanel.close()
                                return     

                except Exception:
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                        return
            
            # Add buttons to the quickaccess toolbar
            if self .quickAccessToolBar().underMouse() is True:
                try:
                    padding = 0
                    # Get the command to be added
                    commandName = widget.currentItem().data(Qt.ItemDataRole.UserRole)
                    # Define a button
                    button = None
                    QuickAction = None
                    # If it is a standard freecad button, set the command accordingly
                    if commandName.endswith("_ddb") is False and "separator" not in commandName:
                        try:
                            # Check if the workbench is loaded. If not, actions will be an empty list
                            # Find the command its workbench and activate it
                            for CommandItem in self.List_Commands:
                                if CommandItem[0] == commandName and CommandItem[3] not in self.isWbLoaded:
                                    Gui.activateWorkbench(CommandItem[3])
                                    self.isWbLoaded[CommandItem[3]] = True
                                    break
                        except Exception:
                            pass
                        QuickAction = Gui.Command.get(commandName).getAction()
                        if commandName.startswith("Std_Macro"):
                            Button = self.CreateButtonFromCommand(commandName, False)
                            QuickAction = Button.defaultAction()
                        if type(QuickAction) is QAction:
                            button = self.CreateToolBarButtonFromCommand(commandName)
                        if type(QuickAction) is list:
                            if len(QuickAction) == 1:
                                button = self.CreateToolBarButtonFromCommand(commandName)
                            elif len(QuickAction) > 1:
                                # set the padding for a dropdown button
                                padding = self.PaddingRight
                                button = self.CreateToolBarButtonFromCommand(commandName, padding)

                    # If it is a custom dropdown, add the actions one by one.
                    if commandName.endswith("_ddb") is True and "separator" not in commandName:
                        # set the padding for a dropdown button
                        padding = self.PaddingRight
                        button = self.CreateToolBarButtonFromCommand(commandName, padding)

                    # Add the button to the quickaccess toolbar
                    if button is not None:
                        IsPresent = False
                        for action in self.quickAccessToolBar().actions():
                            if action.defaultWidget() is not None and action.defaultWidget().objectName() == commandName:
                                action.setEnabled(True)
                                action.setVisible(True)
                                IsPresent = True
                        if IsPresent is False:
                            self.addQuickAccessButton(button)
                            
                        # Add the command to the quickaccess command list
                        if commandName not in self.workBenchDict["quickAccessCommands"]:
                            self.workBenchDict["quickAccessCommands"].append(commandName)

                        self.QuickAccessButtonsToReverse.append(button)
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI: New order for the quickaccess toolbar is: \n{self.workBenchDict['quickAccessCommands']}")
                    
                    if event is not None:
                        event.accept()
                except Exception as e:
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                print(self.workBenchDict["quickAccessCommands"])
                return
         
        # Reorder buttons on panel by Drag        
        if type(widget) is not RibbonPanel and type(widget) is not QToolBar and type(widget) is not QListWidget:
            try:
                # Get the panel
                panel = RibbonPanel()
                QuickAccessToolBar = QToolBar()
                count = 0
                parent = widget.parent()
                while (count < 10):
                    if type(parent) is RibbonPanel:
                        panel = parent
                        break
                    if type(parent) is QToolBar:
                        QuickAccessToolBar = parent
                        break
                    else:
                        parent = parent.parent()
                    count = count + 1
                    
                # Get the gridlayout
                gridLayout: QGridLayout = panel._actionsLayout
                # Hide the dragIndicater and the spacer widgets
                self.dragIndicator_Buttons.hide()
                self.spaceWidget_Left.hide()
                self.spaceWidget_Right.hide()

                if type(parent) is RibbonPanel:
                    replace = False
                    if not widget.geometry().contains(event.pos()):   
                        # Get the workbench name and the panel name                  
                        title = panel.objectName()
                        workbenchName = self.currentCategory().objectName()
                            
                        # Get the coordinates of the drag location
                        xPos_drag = self.target[0]
                        yPos_drag = self.target[1]
                        # Define the original widget
                        OriginalItem = gridLayout.itemAtPosition(xPos_drag, yPos_drag)
                        OriginalWidget = OriginalItem.widget().findChild(CustomControls)
                        
                        # Get the old position of the dragged widget
                        n = 0
                        OldPos = []
                        widgetType = None
                        # Get the type of widget
                        widgetType = widget.parent().parent().findChild(CustomControls)
                        if type(widget) is CustomSeparator:
                            widgetType = widget
                        # If the widgetType is still None, exit
                        if widgetType is None:
                            return
                        
                        # Get the order list, if there isn't one, create it
                        StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", title, "order"], endEmpty=True)
                        OrderList: list = self.workBenchDict["workbenches"][workbenchName]["toolbars"][title]["order"]

                        if type(widgetType) is CustomControls:
                            for n in range(gridLayout.count()):
                                if gridLayout.itemAt(n).widget().findChild(CustomControls) == widgetType:
                                    OldPos = gridLayout.getItemPosition(n)
                                    break
                                
                            # if counter and old position is not empty, Swap the widgets
                            if n > -1 and len(OldPos) > 0 :
                                # Define the dragged widgets
                                DraggedItem = gridLayout.itemAt(n)
                                DraggedWidget = DraggedItem.widget().findChild(CustomControls)

                                OrderList_Compare = []
                                for n in range(gridLayout.count()):
                                    control = gridLayout.itemAt(n).widget().findChild(CustomControls)
                                    separator = gridLayout.itemAt(n).widget().findChild(CustomSeparator)
                                    if control is not None and type(control) is CustomControls:
                                        OrderList_Compare.append(self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=control))
                                    if separator is not None and type(separator) is CustomSeparator:
                                        OrderList_Compare.append(separator.objectName())
                                if OrderList != OrderList_Compare:
                                    OrderList = OrderList_Compare
                                
                                # Get the indexes of the widgets
                                index_originalWidget = OrderList.index(self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=OriginalWidget)) # This is the location were will be dropped
                                if DraggedWidget is not None:
                                    index_newWidget = OrderList.index(self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=DraggedWidget)) # This is the original location of the dragged widget                                                    
                                    if replace is True:                                
                                        # Remove the command name of the original widget from the order list and
                                        # Add the command of the dragged widget in its place
                                        OrderList.pop(index_originalWidget)
                                        OrderList.insert(index_originalWidget, self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=DraggedWidget))
                                        # Remove the command name of the dragged widget from the order list and
                                        # Add the command of the original widget in its place
                                        OrderList.pop(index_newWidget)                                    
                                        OrderList.insert(index_newWidget, self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=OriginalWidget))
                                    else:
                                        # Remove the dragged item from the list
                                        OrderList.pop(index_newWidget)
                                        # Inserted it at the new location
                                        OrderList.insert(index_originalWidget, self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=DraggedWidget))

                        if type(widgetType) is CustomSeparator:
                            for n in range(gridLayout.count()):
                                if gridLayout.itemAt(n).widget().findChild(CustomSeparator) == widgetType:
                                    OldPos = gridLayout.getItemPosition(n)
                                    break
                                
                            # if counter and old position is not empty, Swap the widgets
                            if n > -1 and len(OldPos) > 0 :
                                # Define the dragged widgets
                                DraggedItem = gridLayout.itemAt(n)
                                DraggedWidget = DraggedItem.widget().findChild(CustomSeparator)

                                OrderList_Compare = []
                                for n in range(gridLayout.count()):
                                    control = gridLayout.itemAt(n).widget().findChild(CustomControls)
                                    separator = gridLayout.itemAt(n).widget().findChild(CustomSeparator)
                                    if control is not None and type(control) is CustomControls:
                                        OrderList_Compare.append(self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=control))
                                    if separator is not None and type(separator) is CustomSeparator:
                                        OrderList_Compare.append(separator.objectName())
                                if OrderList != OrderList_Compare:
                                    OrderList = OrderList_Compare
                                
                                # Get the indexes of the widgets
                                index_originalWidget = OrderList.index(self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=OriginalWidget)) # This is the location were will be dropped
                                if DraggedWidget is not None:
                                    index_newWidget = OrderList.index(DraggedWidget.objectName()) # This is the original location of the dragged widget                        
                                    if replace is True:                                
                                        # Remove the command name of the original widget from the order list and
                                        # Add the command of the dragged widget in its place
                                        OrderList.pop(index_originalWidget)
                                        OrderList.insert(index_originalWidget, DraggedWidget.objectName())
                                        # Remove the command name of the dragged widget from the order list and
                                        # Add the command of the original widget in its place
                                        OrderList.pop(index_newWidget)
                                        # OrderList.insert(index_newWidget, OriginalWidget.actions().data())
                                        OrderList.insert(index_newWidget, self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=OriginalWidget))
                                    else:
                                        # Remove the dragged item from the list
                                        OrderList.pop(index_newWidget)
                                        # Inserted it at the new location
                                        OrderList.insert(index_originalWidget, DraggedWidget.objectName())
                                                
                        # Safe the order
                        self.workBenchDict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["order"] = OrderList     
                                                            
                        # Create a new panel
                        workbenchName = self.currentCategory().objectName()
                        newPanel = self.CreatePanel(workbenchName, panel.objectName(), addPanel=False, Dict=self.workBenchDict, ignoreColumnLimit=True, showEnableControl=True, enableSeparator=True, ActivateButtons=True)
                                                                        
                        # Add the panel to the list with long panels
                        if newPanel.panelOptionButton().isVisible():
                            self.longPanels.append(newPanel)
                                                
                        # Replace the panel with the new panel
                        self.currentCategory().replacePanel(panel, newPanel)
                        # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
                        self.setPanelProperties(newPanel)
                        
                        # Update the dict of the currentCategory with the new panel
                        self.currentCategory()._panels[newPanel.objectName()] = newPanel
                        
                        # Close the old panel and the dragindicator
                        panel.close()
                        self.dragIndicator_Buttons.close()
                        
                        if event is not None:
                            event.accept()
                        return

                if QuickAccessToolBar.objectName() == "quickAccessToolBar":
                    widget = event.source()
                    
                    # Use the action stored during the dragmove function
                    beforeAction = self.dragAction_QuickAccess
                    # insert the dragged widget
                    QuickAccessToolBar.insertWidget(beforeAction, widget)

                    # Update the orderlist
                    #
                    # Define the orderlist as the current list of quickaccess commands
                    try:
                        OrderList = self.workBenchDict["quickAccessCommands"]
                        OrderList.remove(widget.objectName())
                        index = OrderList.index(beforeAction.objectName())
                        OrderList.insert(index, widget.objectName())

                        # Set the quickaccessCommands
                        self.workBenchDict["quickAccessCommands"] = OrderList
                        
                        # Delete the drag indicater
                        try:
                            QuickAccessToolBar.removeAction(self.dragAction_QuickAccess)
                            QuickAccessToolBar.removeAction(self.dragIndicator_QuickAccess)
                        except Exception:
                            pass
                    except Exception:
                        try:
                            QuickAccessToolBar.removeAction(self.dragAction_QuickAccess)
                            QuickAccessToolBar.removeAction(self.dragIndicator_QuickAccess)
                        except Exception:
                            pass

                if event is not None:
                    event.accept()
                return
            except Exception as e:
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    return
        
        # Reorder panels by drag           
        if type(widget) is RibbonPanel:
            try:
                # Get the position (index, position)
                position = self.find_drop_location(event)

                # Create a new panel
                workbenchName = self.currentCategory().objectName()
                newPanel = self.CreatePanel(workbenchName, widget.objectName(), False, self.workBenchDict,  ignoreColumnLimit=True, showEnableControl=True, ActivateButtons=True)

                # Add the new panel
                self.currentCategory().insertWidget(newPanel,position[0])
                # For some reason, the font of the panel title will be reset after replacing a panel, set its properties again.
                self.setPanelProperties(newPanel)
                
                # Update the dict of the currentCategory with the new panel
                panels = {}
                for title, panel in self.currentCategory().panels().items():
                    StandardFunctions.add_keys_nested_dict(panels, [title])
                    if panel.objectName() == newPanel.objectName():
                        panels[title] = newPanel
                    else:
                        panels[title] = panel
                self.currentCategory()._panels = panels
                
                # Close the current panel
                widget.close()

                # Create the current orderlist from the panels
                if "order" not in self.workBenchDict["workbenches"][workbenchName]["toolbars"]:
                    StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", workbenchName, "toolbars", "order"], endEmpty=True)
                    self.workBenchDict["workbenches"][workbenchName]["toolbars"]["order"] = []
                OrderList:list = self.workBenchDict["workbenches"][workbenchName]["toolbars"]["order"]
                # if a panel is not in the orderlist, add it
                for title, panel in self.currentCategory().panels().items():
                    if panel.objectName() not in OrderList:
                        OrderList.append(panel.objectName())
                # if an item in the orderlist is not in the panel list, remove it from the order list
                for panelItem in OrderList:
                    isInList = False
                    for title, panel in self.currentCategory().panels().items():
                        if title == panelItem:
                            isInList = True
                    if isInList is False:
                        OrderList.remove(panelItem)
                
                # Add the widget in the new place of the order list
                OrderIndex = position[0]
                if widget.objectName() in OrderList:
                    OrderList.remove(widget.objectName())
                OrderList.insert(OrderIndex, widget.objectName())
                
                # Update the workbench dict
                self.workBenchDict["workbenches"][workbenchName]["toolbars"]["order"] = OrderList
                
                # Close the drag indicator
                self.dragIndicator_Panels.close()
            except Exception as e:
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    return
                                           
        if event is not None:
            event.accept()
        return True

    def find_drop_location(self, event, panel=None):
        """
        Determines the drop location in a grid layout based on the position of a drag-and-drop event.
        Args:
            event (QEvent): The drag-and-drop event containing the position and source widget.
        Returns:
            list: A list containing the following elements:
                - Row
                - Column
                - Rowspan
                - Columnspan
        Notes:
            - The method calculates the grid position (row and column) by comparing the event's position
              with the global positions of widgets in the grid layout.
            - Assumes the parent widget has a `_actionsLayout` attribute that is a QGridLayout.
        """

        # Get the position as a point
        pos = event.pos()       
        # Get the widget
        widget = event.source()
        # Give the position an offset for a more natural drag
        pos.setX(pos.x() - (widget.width()/2))
        pos.setY(pos.y() - (widget.height()/2))
        
        if type(widget) is not RibbonPanel:
            # Get the panel
            if panel is None:
                panel = RibbonPanel()
                count = 0
                parent = widget.parent()
                while (count < 10):
                    if type(parent) is RibbonPanel:
                        panel = parent
                        break
                    else:
                        parent = parent.parent()
                    count = count + 1
            gridLayout: QGridLayout = panel._actionsLayout
            # Define the placeholders for x- and y-coordinates as grid positions
            xPos = 0
            yPos = 0

            # Get the column
            Column = 0
            for Column in range(gridLayout.columnCount()):
                item = gridLayout.itemAtPosition(0, Column)
                if item is not None:
                    w = item.widget()
                    if w is not None:
                        Widget_X = w.mapTo(self,w.pos()).x()

                        if w.mapTo(panel, pos).x() < Widget_X:
                            yPos = Column
                            break

            # Get the row
            Row = 0
            for Row in range(gridLayout.rowCount()):
                item = gridLayout.itemAtPosition(Row, Column)
                if item is not None:
                    w = item.widget()
                    if w is not None:
                        Widget_y = w.mapTo(self,w.pos()).y()

                        if w.mapTo(panel, pos).y() < Widget_y:
                            xPos = Row
                            break

            # Return then coordinates as grid positions
            w_origin = None
            try:
                w_origin = gridLayout.itemAtPosition(xPos, yPos).widget()
                widget = w_origin.children()[1]
                if widget.objectName() == "spacer":
                    return None
                index = gridLayout.indexOf(w_origin)
                position: object = gridLayout.getItemPosition(index)
                return [position[0], position[1], position[2], w_origin]
            except Exception as e:
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                return None
        
        if type(widget) is RibbonPanel:
            layout = self.currentCategory()._categoryLayout
            for i in range(layout.count()):
                item = layout.itemAt(i)
                if item is not None:
                    w= item.widget()
                    Widget_X = w.mapTo(self,w.pos()).x() 
                    # Widget_X = Widget_X + w.width() * 0.5
                    
                    if w.mapTo(self.currentCategory(), pos).x() < Widget_X:
                        return [i, Widget_X]
        return None
    # endregion

    # region - Standard ribbon functions
    def connectSignals(self):
        self.tabBar().currentChanged.connect(self.onUserChangedWorkbench)
        mw.workbenchActivated.connect(self.onWbActivated)
        return

    def disconnectSignals(self):
        self.tabBar().currentChanged.disconnect(self.onUserChangedWorkbench)
        mw.workbenchActivated.disconnect(self.onWbActivated)
        return

    def onUserChangedWorkbench(self, tabActivated=True):
        """
        Import selected workbench toolbars to ModernMenu section.
        """                
        if len(mw.findChildren(QDockWidget, "Ribbon")) > 0:
            if Parameters.AUTOHIDE_RIBBON is False:
                self.UnfoldRibbon()
            # else:
            #     self.FoldRibbon(True)

        index = self.tabBar().currentIndex()
        tabName = self.tabBar().tabText(index)
        WorkBenchName = ""

        if tabName is not None and tabName != "" and tabName != "test":
            # activate selected workbench
            tabName = tabName.replace("&", "")
            if self.wbNameMapping[tabName] is not None and self.SuspendBuildPanels is False:                
                WorkBenchName = self.wbNameMapping[tabName]
                Gui.activateWorkbench(WorkBenchName)

            if tabActivated is True:
                self.onWbActivated()
                self.ApplicationMenus()           
        
        # hide normal toolbars
        self.hideClassicToolbars()
        
        if self.CustomizeEnabled and self.SuspendBuildPanels is False:
            self.on_Customize_Clicked()
        
        # Emit a signal when switching to a new tab. Used to update the "addcommands" panel
        self.TabChanged.emit()
        return

    def onWbActivated(self, UpdatePanels = True):        
        if len(mw.findChildren(QDockWidget, "Ribbon")) > 0:
            if Parameters.AUTOHIDE_RIBBON is False:
                self.UnfoldRibbon()
            # else:
            #     self.FoldRibbon(True)

        # Set the text color depending in tabstyle
        if Parameters.TABBAR_STYLE != 1:
            self.tabBar().setStyleSheet(
                "QTabBar::tab {color: "
                + StyleMapping_Ribbon.ReturnStyleItem("FontColor")
                + ";}"
            )
        if Parameters.TABBAR_STYLE == 1:
            self.tabBar().setStyleSheet( 
                "QTabBar::tab {background: "
                + StyleMapping_Ribbon.ReturnStyleItem("Background_Color", True, True)
                + ";color: "
                + StyleMapping_Ribbon.ReturnStyleItem("Background_Color", True, True)
                + ";min-width: "
                + str(self.TabBar_Size-3)
                + "px;max-width: "
                + str(self.TabBar_Size-3)
                + "px;" 
                + "padding-left: 6px;"
                + "padding-right: 3px;"
                + "margin: 3px"
                + ";}"
                + "QTabBar::tab:selected, QTabBar::tab:hover { "
                + "background: "
                + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                + ";color: "
                + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                + ";}"
            )
        # Make sure that the tooltip has the correct color settings
        styleSheet = self.tabBar().styleSheet()
        self.tabBar().setStyleSheet(styleSheet + """\nQToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }""")

        # ensure that workbench is already loaded
        workbench = Gui.activeWorkbench()    
        if not hasattr(workbench, "__Workbench__"):
            # XXX for debugging purposes
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: Workbench {workbench.MenuText} not loaded when trying to activate the workbench.\nTried again after 1000ms.", 'Warning')

            # wait for 0.1s hoping that after that time the workbench is loaded
            Timer.timeout.connect(self.onWbActivated)
            Timer.setSingleShot(True)
            Timer.start(1000)
            return
        
        workbenchName = workbench.name()
        self.isWbLoaded[workbenchName] = True

        # switch tab if necessary
        if self.CustomizeEnabled is False: 
            self.updateCurrentTab()
            
        # Temporarily fix for issue were removed global panels keep being present 
        # due to not correct updated ribbonStructure
        with open(Parameters.RIBBON_STRUCTURE_JSON, "r") as file:
            self.ribbonStructure = json.load(file)

        # create panels. Do this after updateCurrentTab.
        # Otherwise, the sketcher workbench won;t be loaded properly the first time
        if self.CustomizeEnabled is False:
            self.buildPanels(self.ribbonStructure)            
        # if self.CustomizeEnabled and self.SuspendBuildPanels is False:
        if self.CustomizeEnabled is True:
            self.buildPanels(Dict=self.workBenchDict)
        
        # hide normal toolbars
        self.hideClassicToolbars()
        
        # # Update any toolbar name
        # self.UpdateToolBar_Keys(workbenchName)
        
        if self.CustomizeEnabled and self.SuspendBuildPanels is False:
            self.on_Customize_Clicked()
            
        # Enable the dockwidgets based on the saved data
        if UpdatePanels is True:
            for dockWidget in mw.findChildren(QDockWidget):
                if "PanelStates" in self.ribbonStructure and dockWidget.objectName() in self.ribbonStructure["PanelStates"]:                
                    try:
                        if bool(self.ribbonStructure["PanelStates"][dockWidget.objectName()][0]) is True:    
                            if self.ribbonStructure["PanelStates"][dockWidget.objectName()][1] == "Left":
                                dockWidget.setDockLocation(Qt.DockWidgetArea.LeftDockWidgetArea)
                            if self.ribbonStructure["PanelStates"][dockWidget.objectName()][1] == "Right":
                                dockWidget.setDockLocation(Qt.DockWidgetArea.RightDockWidgetArea)
                            if self.ribbonStructure["PanelStates"][dockWidget.objectName()][1] == "Top":
                                dockWidget.setDockLocation(Qt.DockWidgetArea.TopDockWidgetArea)
                            if self.ribbonStructure["PanelStates"][dockWidget.objectName()][1] == "Bottem":
                                dockWidget.setDockLocation(Qt.DockWidgetArea.BottomDockWidgetArea)
                                
                            for tabifiedDockwidget in self.ribbonStructure["PanelStates"][dockWidget.objectName()][2]:
                                dockWidget_2 = mw.findChild(QDockWidget, tabifiedDockwidget)
                                if dockWidget_2 is not None:
                                    mw.tabifyDockWidget(dockWidget, dockWidget_2)
                                                
                            dockWidget.show()     
                            dockWidget.setFloating(False)   
                            dockWidget.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
                            dockWidget.adjustSize()
                        if bool(self.ribbonStructure["PanelStates"][dockWidget.objectName()][0]) is False: 
                            dockWidget.close()
                    except:  # noqa: E722
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            
            # Lock the toolbars
            self.LockToolbars(self.toolbarsLocked)
        return

    def onTabBarClicked(self):
        self.UnfoldRibbon()
        self.setRibbonVisible(True)
        self.ApplicationMenus()

        # hide normal toolbars
        self.hideClassicToolbars()

        return

    def updateCurrentTab(self):
        currentWbIndex = self.tabBar().indexOf(Gui.activeWorkbench().MenuText)
        currentTabIndex = self.tabBar().currentIndex()

        if currentWbIndex != currentTabIndex:
            self.disconnectSignals()
            self.tabBar().setCurrentIndex(currentWbIndex)
            self.connectSignals()            
        self.ApplicationMenus()
            
        # hide normal toolbars
        self.hideClassicToolbars()

        return

    # endregion

    # region - Functions for building the ribbon
    def createModernMenu(self):
        """
        Create menu tabs.
        """
        # Define a label for the menu
        Text = QLabel()
        Text.setText(translate("FreeCAD Ribbon", "Menu"))
        # Get its metrics
        FontMetrics = QFontMetrics(Text.font())
        # Define a layout and add the label
        Layout = QHBoxLayout()
        Layout.addWidget(Text, 0, Qt.AlignmentFlag.AlignRight)
        Layout.setContentsMargins(0, 0, 0, 0)
        # Add the layout to the menu button
        self.applicationOptionButton().setLayout(Layout)
        self.applicationOptionButton().setContentsMargins(9, 0, 9, 0)
        # Set the size of the menu button
        self.applicationOptionButton().setFixedSize(
            self.QuickAccessButtonSize
            + FontMetrics.boundingRect(Text.text()).width()
            + 12,
            self.QuickAccessButtonSize,
        )
        self.applicationOptionButton().setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        # Set the icon
        if Parameters.HIDE_MENU_ICON is False:
            self.setApplicationIcon(Gui.getIcon("freecad"))
            # Set the styling of the button including padding
            self.applicationOptionButton().setStyleSheet(
                StyleMapping_Ribbon.ReturnStyleSheet(
                    "applicationbutton",
                    padding_top="2px",
                    padding_right=str(FontMetrics.horizontalAdvance(Text.text(), -1) + 12)+ "px",
                    padding_bottom="2px",
                    radius="4px",
                )
            )
        if Parameters.HIDE_MENU_ICON is True:
            self.setApplicationIcon(QIcon())
            self._titleWidget.applicationButton().setText("")
            # Set the styling of the button including padding
            self.applicationOptionButton().setStyleSheet(
                StyleMapping_Ribbon.ReturnStyleSheet(
                    "applicationbutton",
                    padding_right=str(24)
                    + "px",
                    radius="4px",
                )
            )

        # add the menus from the menubar to the application button
        self.ApplicationMenus()

        # add quickaccess buttons        
        toolbarWidth = self.BuildQuickToolbar(self.ribbonStructure["quickAccessCommands"])

        self.quickAccessToolBar().show()
        # Set the height of the quickaccess toolbar
        self.quickAccessToolBar().setMinimumHeight(self.QuickAccessButtonSize)

        # Set the minimum width of the quickaccess toolbar.
        
        self.quickAccessToolBar().setMinimumWidth(self.applicationOptionButton().width() + toolbarWidth)
        # Set the size policy
        self.quickAccessToolBar().setSizePolicy(
            QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding
        )
        # needed for excluding from hiding toolbars
        self.quickAccessToolBar().setObjectName("quickAccessToolBar")
        self.quickAccessToolBar().setWindowTitle("quickAccessToolBar")
        
        # Set the tabbar height and textsize
        self.tabBar().setContentsMargins(0, 0, 0, 0)
        font = self.tabBar().font()
        font.setPixelSize(Parameters.FONTSIZE_TABS)
        self.tabBar().setFont(font)

        self.tabBar().setIconSize(QSize(self.TabBar_Size - 6, self.TabBar_Size - 6))
        styleSheet = self.tabBar().styleSheet()
        self.tabBar().setStyleSheet(styleSheet + "\nQTabBar {margin: 0px;padding: 0px;height: " + str(self.TabBar_Size) + ";color: " + StyleMapping_Ribbon.ReturnStyleItem("FontColor")  + "}")
        
        # Correct colors when no stylesheet is selected for FreeCAD.
        self.quickAccessToolBar().setStyleSheet("""QToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }"""
                )
        if Parameters.ENABLE_BACKGROUND_COLOR is True:
            FreeCAD_preferences = App.ParamGet(
                "User parameter:BaseApp/Preferences/MainWindow"
            )
            currentStyleSheet = FreeCAD_preferences.GetString("StyleSheet")
            if currentStyleSheet == "":
                hexColor = StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                # Set the quickaccess toolbar background color
                self.quickAccessToolBar().setStyleSheet(
                    "background-color: " + hexColor + ";"
                )

        # Get the order of workbenches from Parameters
        WorkbenchOrderedList: list = Parameters.TAB_ORDER.split(",")
        # Check if there are workbenches that are not in the orderlist
        IsInList = False
        for InstalledWB in Gui.listWorkbenches().keys():
            for i in range(len(WorkbenchOrderedList)):
                if WorkbenchOrderedList[i] == InstalledWB:
                    IsInList = True
            if IsInList is False:
                WorkbenchOrderedList.append(InstalledWB)
            IsInList = False
        # There is an issue with the internal assembly wb showing the wrong panel
        # when assembly4 wb is installed and positioned for the internal assembly wb
        for i in range(len(WorkbenchOrderedList)):
            if (
                WorkbenchOrderedList[i] == "Assembly4Workbench"
                or WorkbenchOrderedList[i] == "Assembly3Workbench"
            ):
                try:
                    index_1 = WorkbenchOrderedList.index(WorkbenchOrderedList[i])
                    index_2 = WorkbenchOrderedList.index("AssemblyWorkbench")

                    WorkbenchOrderedList.pop(index_2)
                    WorkbenchOrderedList.insert(index_1, "AssemblyWorkbench")

                    break
                except Exception:
                    pass
        param_string = ""
        for i in range(len(WorkbenchOrderedList)):
            if WorkbenchOrderedList[i] != "":
                param_string = param_string + "," + WorkbenchOrderedList[i]
        Parameters_Ribbon.Settings.SetStringSetting("TabOrder", param_string)
        Parameters.TAB_ORDER = param_string

        # add category for each workbench
        self.tabBar().setAcceptDrops(True)
        self.tabBar().setMovable(True)
        for i in range(len(WorkbenchOrderedList)):
            for workbenchName, workbench in list(Gui.listWorkbenches().items()):
                if workbenchName == WorkbenchOrderedList[i]:
                    name = workbench.MenuText.replace("&", "")
                    if (
                        name != ""
                        and name not in self.ribbonStructure["ignoredWorkbenches"]
                        and name != "<none>"
                        and name is not None
                    ):
                        self.wbNameMapping[name] = workbenchName
                        self.isWbLoaded[name] = False

                        # Set the title
                        category = self.addCategory(name)
                        category.setObjectName(workbenchName)

                        # Set the tabbar according the style setting
                        if Parameters.TABBAR_STYLE <= 1:
                            # set tab icon
                            icon: QIcon = self.ReturnWorkbenchIcon(workbenchName)
                            self.tabBar().setTabIcon(len(self.categories()) - 1, icon)
                        if Parameters.TABBAR_STYLE == 2:
                            self.tabBar().setTabIcon(len(self.categories()) - 1, QIcon())

                        # Set the tab data
                        self.tabBar().setTabData(len(self.categories()) - 1, workbenchName)
                        
                        # Set the font                 
                        Font = QFont()
                        Font.setPixelSize(Parameters.FONTSIZE_TABS)
                        self.tabBar().setFont(Font)
                        self.tabBar().setTabTextColor(len(self.categories()) - 1, StyleMapping_Ribbon.ReturnStyleItem("FontColor"))

                        # Set the tooltip
                        MenuText = workbench.MenuText
                        ToolTipText = workbench.ToolTip
                        if (
                            ToolTipText.lower() != MenuText.lower() + " workbench"
                            and MenuText.lower() != ToolTipText.lower()
                        ):
                            MenuText = (
                                f"<b>{workbench.MenuText}</b><br>{workbench.ToolTip}"
                            )
                        else:
                            MenuText = f"<b>{MenuText}<b>"

                        self.tabBar().setTabToolTip(len(self.categories()) - 1, MenuText)

                        # Hide or show the tab
                        Enabled = True
                        if workbenchName in self.ribbonStructure["workbenches"]:  # noqa: SIM102
                            # If enabled is present, set the checkbox accordingly
                            if "Enabled" in self.ribbonStructure["workbenches"][workbenchName]:  # noqa: SIM102
                                if self.ribbonStructure["workbenches"][workbenchName]["Enabled"] is False:
                                    Enabled = False
                        self.tabBar().setTabEnabled(len(self.categories()) - 1, True)
                        self.tabBar().setTabVisible(len(self.categories()) - 1, Enabled)                                  
        
        # Override the mousemove event to enable drag for tabs
        def mouseMoveEvent(self, e, Enabled):
            if e.buttons() == Qt.MouseButton.LeftButton and Enabled is True:
                try:
                    drag = QDrag(self)
                    mime = QMimeData()
                    drag.setMimeData(mime)

                    drag.exec_(Qt.DropAction.MoveAction)
                except Exception as e:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
        self.tabBar().mouseMoveEvent = lambda e: mouseMoveEvent(self.currentCategory() ,e, self.CustomizeEnabled)
      
        # Set the size of the collapseRibbonButton
        self.collapseRibbonButton().setFixedSize(
            self.RightToolBarButtonSize, self.RightToolBarButtonSize
        )

        # add the searchbar if available
        SearchBarWidth = self.AddSearchBar()
        if Parameters.TOOLBAR_POSITION == 0:
            spacer = QWidget()
            spacer.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
            spacer.setFixedWidth(10)
            if SearchBarWidth > 10:
                BeforeAction = self.rightToolBar().actions()[2]
            else:
                BeforeAction = self.rightToolBar().actions()[1]
            self.rightToolBar().insertWidget(BeforeAction, spacer)
                                
        # Add an overlay toggle button if overlay is enabled
        if Parameters.USE_OVERLAY is True:
            OverlayButton = QToolButton()
            # OverlayButton.setIcon(QIcon(os.path.join(pathIcons, "Draft_Layer.svg")))
            OverlayButton.setIcon(mw.style().standardIcon(QStyle.StandardPixmap.SP_TitleBarMaxButton))
            OverlayButton.setToolTip(
                translate("FreeCAD Ribbon", "Toggle overlay ")
            )
            OverlayButton.setFixedSize(
                self.RightToolBarButtonSize, self.RightToolBarButtonSize
            )
            OverlayButton.clicked.connect(self.on_overlayButton_toggled)
            # is now set to replace the pin button
            # self.rightToolBar().addWidget(OverlayButton)
        
        # add the helpMenu to the right toolbar 
        self._titleWidget._helpButton.deleteLater() # Remove the original helpbutton
        # Create a new helpbutton
        HelpButton = RightToolButton(Menu=self.HelpMenu, Size=self.RightToolBarButtonSize, MenuButtonSpace=self.MenuButtonSpace, Icon=Gui.getIcon("help-browser"))             
        # Create the widget action from the button
        WidgetAction = QWidgetAction(self.rightToolBar())
        WidgetAction.setDefaultWidget(HelpButton)
        # Add the widgetaction to the toolbar      
        self.rightToolBar().addAction(WidgetAction)
        
        # add the settingsmenu to the right toolbar 
        SettingsButton = RightToolButton(Menu=self.SettingsMenu, Size=self.RightToolBarButtonSize, MenuButtonSpace=self.MenuButtonSpace, Icon=Gui.getIcon("Std_DlgParameter.svg"))              
        # Create the widget action from the button
        WidgetAction = QWidgetAction(self.rightToolBar())
        WidgetAction.setDefaultWidget(SettingsButton)
        # Add the widgetaction to the toolbar      
        self.rightToolBar().addAction(WidgetAction)
        
        # Add controls for the tabgroup function
        self.ComboBox = QComboBox()
        self.ComboBox.setObjectName("GroupBox")
        self.ComboBox.setFixedWidth(150)
        self.ComboBox.addItem("All")        
        self.ComboBox.setToolTip(translate("FreeCAD Ribbon", "Select a tab group"))
        self.ComboBox.setStyleSheet("""QToolTip {
                        background-color: #FFFFE1;
                        color: black;
                        border: black solid 1px;
                        border-radius: 2px;
                    }
                    QComboBox {
                        padding-left: 6px;
                    }       
                    """
                )
        # Adjust the font size to the toolbar height    
        Font = QFont()
        Font.setPixelSize(self.RightToolBarButtonSize *0.5)
        self.ComboBox.setFont(Font)
        self.ComboBox.setFixedHeight(self.RightToolBarButtonSize)
        self.ComboBox.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.ComboBox.currentTextChanged.connect(lambda: self.on_Group_Changed(self.ComboBox.currentText( )))
        if "tabGroups" in self.ribbonStructure:
            List = []
            for key in self.ribbonStructure["tabGroups"].keys(): List.append(key)
            List.sort()
            for group in List:
                index = self.ComboBox.findText(group)
                if index == -1:
                    self.ComboBox.addItem(group)
                    
        # Add a button for the TabGroup dialog
        self.TabGroupDialog = QToolButton()
        self.TabGroupDialog.setIcon(QPixmap(os.path.join(pathIcons, "TabGroupDialog.svg")))
        self.TabGroupDialog.setFixedWidth(self.RightToolBarButtonSize)
        self.TabGroupDialog.setContentsMargins(0,0,0,0)
        self.TabGroupDialog.setToolTip(translate("FreeCAD Ribbon", "Create or update tab groups"))
        styleSheet = (
            "QToolTip {"
            + "background-color: #FFFFE1;"
            + "color: black;"
            + "border: black solid 1px;"
            + "border-radius: 2px;}"
            + "QToolButton, QToolButton:hover {"
            + "min-height: "
            + str(self.RightToolBarButtonSize-6)
            + "px;padding: 0px;margin: 3px;}"
        )
        self.TabGroupDialog.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("toolbutton") + styleSheet)
        self.TabGroupDialog.clicked.connect(self.loadTabGroupDialog) 
     
        # Create a spacer  
        spacer = QWidget()
        spacer.setFixedWidth(6)
        # Add them to the right toolbar
        self.rightToolBar().addWidget(spacer)
        self.rightToolBar().addWidget(self.ComboBox)
        self.rightToolBar().addWidget(self.TabGroupDialog)
                
        # if the FreeCAD titlebar is hidden,add close, minimize and maximize buttons
        padding = "2px"
        if Parameters.HIDE_TITLEBAR_FC is True:
            spacer = QWidget()
            spacer.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
            spacer.setFixedWidth(10)
            if Parameters.TOOLBAR_POSITION == 1:
                spacer.setFixedWidth(5)
            self.rightToolBar().addWidget(spacer)

            # Minimize button
            MinimzeButton = QToolButton()
            MinimzeButton.setStyleSheet(
                StyleMapping_Ribbon.ReturnStyleSheet(
                    control="toolbutton",
                    radius="2px",
                    padding_left=padding,
                    padding_top=padding,
                    padding_bottom=padding,
                    padding_right=padding,
                )
            )
            MinimzeButton.setIcon(
                StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[3]
            )
            MinimzeButton.clicked.connect(self.MinimizeFreeCAD)
            MinimzeButton.setFixedSize(
                self.RightToolBarButtonSize, self.RightToolBarButtonSize
            )
            MinimzeButton.adjustSize()
            self.rightToolBar().addWidget(MinimzeButton)
            # Restore button
            RestoreButton = QToolButton()
            RestoreButton.setObjectName("RestoreButton")
            RestoreButton.setStyleSheet(
                StyleMapping_Ribbon.ReturnStyleSheet(
                    control="toolbutton",
                    radius="2px",
                    padding_left=padding,
                    padding_top=padding,
                    padding_bottom=padding,
                    padding_right=padding,
                )
            )
            RestoreButton.setIcon(
                StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[2]
            )
            RestoreButton.clicked.connect(self.RestoreFreeCAD)
            RestoreButton.setFixedSize(
                self.RightToolBarButtonSize, self.RightToolBarButtonSize
            )
            RestoreButton.adjustSize()
            self.rightToolBar().addWidget(RestoreButton)
            # Close button
            CloseButton = QToolButton()
            CloseButton.setStyleSheet(
                StyleMapping_Ribbon.ReturnStyleSheet(
                    control="toolbutton",
                    radius="2px",
                    padding_left=padding,
                    padding_top=padding,
                    padding_bottom=padding,
                    padding_right=padding,
                    HoverColor="#e62424",
                )
            )
            CloseButton.setIcon(
                StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[0]
            )
            CloseButton.clicked.connect(self.CloseFreeCAD)
            CloseButton.setFixedSize(
                self.RightToolBarButtonSize, self.RightToolBarButtonSize
            )
            CloseButton.adjustSize()
            self.rightToolBar().addWidget(CloseButton)
        else:
            self.setTitle("")

        # Add a separator
        self.SettingsMenu.addSeparator()   
        
        # Add a beta button when showing the settings menu. 
        # Otherwise the button will be removed when using the context menus for the buttons
        def LoadBetaButton():
             # if present remove the old switch
            for action in self.SettingsMenu.actions():
                if type(action) is CheckBoxAction:
                    action.checkStateChanged.disconnect()
                    self.SettingsMenu.removeAction(action)
            # Add a switch to enable beta functions 
            switch = CheckBoxAction(self, "Enable béta functions")
            self.SettingsMenu.addAction(switch)
            switch.setChecked(Parameters.BETA_FUNCTIONS_ENABLED)            
            toolTipText = (translate("FreeCAD Ribbon",
        """<b>Béta functions</b><br></br><i>
        Enables a new customisation enviroment and context menu for the ribbon. 
        <br></br>The following functions are always present:
        <ul>
            <li>Select a predefined layout:</li><ul>
                <li>Default.(a mix of large, medium and small buttons)</li>
                <li>Large and medium buttons</li>
                <li>All medium</li>
                <li>All small</li>
                </ul>
            <li>Select a user layout if present</li>
            <li>Enable or disable panels.</li>
            <li>Enable or disable toolbars</li>
            <li>Enable or disable tabs</li>
            </ul>
        <br></br>With the customisation enviroment activated, the following customizations can be done:
        <ul>            
            <li>Save your layout as a user layout</li>
            <li>Import and export layouts</li>
            <li>Restore a layout from a backup</li>            
            <li>Reorder tabs by drag.</li>
            <li>Add tabs to groups. Creates a group if it doesn't exits</li>
            <li>Enable or disable text for individual buttons.
            <li>Set the button type to:<ul>
                <li>Small  -> three rows of buttons, text on the right side.</li>
                <li>Medium -> two rows of buttons, text on the right side.</li>
                <li>Large -> One button row, text below the button.</li>
                </lu>
            </li>
            <li>Change the text of a button.</li>
            <li>Reorder the buttons by dragging. Currently only drag within their panels is supported.</li>            
            <li>Add and remove separators.</li>
            <li>Reorder panels by dragging.</li>
            <li>Change the title of a panel.</li>
            <li>Add or remove buttons by drag/drop from the dialog</li>
            <li>Create new panels</li>
            <li>Combine panels into one new panel</li>
            <li>Create dropdown buttons</li>
            <li>Create macro buttons</li>
        </ul>
        <br></br>
        To start the customisation enviroment, right click on the ribbon (outside the buttons) and click customize.
        The customization enviroment is enabled and with a right click on a button, its properties can be changed.
        Right click on the ribbon agian to save and exit the customisation enviroment.</i>
        """
        ))
            switch.setToolTip(toolTipText)
            switch.checkStateChanged.connect(lambda e, x=switch: self.on_ToggleBetaFunctions_toggled(x, e))       
            if Parameters.BETA_FUNCTIONS_ENABLED is True:
                self.BetaFunctionsEnabled = True
                switch.setCheckState(Qt.CheckState.Checked)
                switch.setChecked(True)
            else:
                self.BetaFunctionsEnabled = False   
                switch.setCheckState(Qt.CheckState.Unchecked)
                switch.setChecked(False)    
            switch.setStyleSheet(
                "QCheckBox, QLabel, QWidget { "
                + "text-align:left;"
                + "background-color: none;"
                + "border-radius: 0px;"
                + "spacing: 0px;"
                + "padding: 3px;"
                + "padding-left: 0px;}"
                + "QCheckBox:hover, QLabel:hover, QWidget:hover {background: "
                + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                + ";}"
            ) 
            Font = QFont()
            Font.setPixelSize(Parameters.FONTSIZE_MENUS)
            switch.label.setFont(Font) 
            
        # Connect the function to load the beta button
        self.SettingsMenu.aboutToShow.connect(LoadBetaButton)
        
        # Add a expanding spacer to the right toolbar
        BeforeAction = self.rightToolBar().actions()[2]     
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.rightToolBar().insertWidget(BeforeAction, spacer)
        
        # Set the width of the right toolbar
        RightToolbarWidth = (
            SearchBarWidth
            + 3 * (self.RightToolBarButtonSize + 16)
        )
        self.rightToolBar().setMinimumWidth(RightToolbarWidth)
        self.setRightToolBarHeight(self.RibbonMinimalHeight)
        
        # Set the size policy
        self.rightToolBar().setSizePolicy(
            QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.MinimumExpanding
        )
        self.rightToolBar().setSizeIncrement(1, 1)
        # Set the objectName for the right toolbar. needed for excluding from hiding.
        self.rightToolBar().setObjectName("rightToolBar")
        self.rightToolBar().setFixedHeight(self.RightToolBarButtonSize+3)
        return

    # Add the searchBar if it is present
    def AddSearchBar(self):        
        TB = mw.findChildren(QToolBar, "SearchBar")
        width = 10
        
        try:
            preferences = App.ParamGet("User parameter:BaseApp/Preferences/Mod/SearchBar")
            if preferences.GetBool("EnableToolbars") is False:
                return width
        except Exception:
            pass
        
        if TB is not None:
            try:
                import SearchBoxLight

                width = 10 * self.RightToolBarButtonSize
                sea: QLineEdit = SearchBoxLight.SearchBoxLight(
                    getItemGroups=lambda: __import__("GetItemGroups").getItemGroups(),
                    getToolTip=lambda groupId, setParent: __import__(
                        "GetItemGroups"
                    ).getToolTip(groupId, setParent),
                    getItemDelegate=lambda: __import__(
                        "IndentedItemDelegate"
                    ).IndentedItemDelegate(),
                )
                sea.resultSelected.connect(
                    lambda index, groupId: __import__("GetItemGroups").onResultSelected(
                        index, groupId
                    )
                )
                
                # Adjust the font size to the toolbar height
                Font = QFont()
                Font.setPixelSize(self.RightToolBarButtonSize *0.5)
                sea.setFont(Font)
                
                # Set the stylesheet specific for use in the RibbonUI
                StyleSheet = (
                        """background: """
                        + "white;"
                        + "color: black"
                        + """;"""
                    )
                sea.setStyleSheet(StyleSheet)
                # Set the focus policy to clickFocus. This way it cannot take focus unless clicked
                # This prevents focus during other processes
                sea.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
                
                # Add leave and enter events, 
                # so the input is only possible when the cursor is above the widget
                def SearchBar_LeaveEvent(e):
                    sea.setReadOnly(True)

                sea.leaveEvent = lambda e: SearchBar_LeaveEvent(e)
                
                def SearchBar_EnterEvent(e):
                    sea.setReadOnly(False)
                    
                sea.enterEvent = lambda e: SearchBar_EnterEvent(e)
                
                # Set the size
                sea.setFixedSize(width, self.RightToolBarButtonSize)
                
                # Add it to the right toolbar
                BeforeAction = self.rightToolBar().actions()[1]
                self.rightToolBar().insertWidget(BeforeAction, sea)
            except Exception:
                pass
        # return the widht, so that the correct width can be set for the right toolbar
        return width
        
    # Function to create the application menu
    def ApplicationMenus(self):
        # Add a file menu
        ApplictionMenu = self.addFileMenu()

        # add the menus from the menubar to the application button
        MenuBar = mw.menuBar()
        
        # Create a accessories menu
        AccessoriesMenu = None
        AccessoriesMenuPresent = False
        for action in MenuBar.children():
            try:
                if action.objectName() == "AccessoriesMenu":
                    AccessoriesMenuPresent = True
                    AccessoriesMenu = action.menu()
                    break               
            except Exception:
                pass
        if AccessoriesMenuPresent is True:
            if self.AccessoriesMenu is None:
                self.AccessoriesMenu = QMenu()
                subMenus = []
                for subAction in AccessoriesMenu.actions():
                    subMenus.append(subAction)
                self.AccessoriesMenu.addActions(subMenus)

        # Set a stylesheet specific for the menubar. Otherwise the fontsize of the menus will not be applied
        StyleSheet_MenuBar = (
            "* {font-size: " + str(Parameters.FONTSIZE_MENUS) + "px;}"
            + """QToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }"""
        )
        MenuBar.setStyleSheet(StyleSheet_MenuBar)
        # # Add the actions of the menubar to the application menu
        for child in MenuBar.actions():
            if child.objectName() != "&Help" and child.objectName != "AccessoriesMenu":
                ApplictionMenu.addAction(child)
            if (
                child.objectName() == "AccessoriesMenu"
                and self.AccessoriesMenu is not None
            ):
                ApplictionMenu.addMenu(self.AccessoriesMenu)
                
        # Replace the toolbar and panel actions with custom ones to control the behavior
        #
        # Define a variable for the toolbar menu and panel menu
        ToolBar_Menu = None                
        Panel_Menu = None
        # Get the active workbench
        workBench = Gui.activeWorkbench()
        # Store the panel names
        panel_Names = []
        for dockWidget in mw.findChildren(QDockWidget):
            if dockWidget.objectName() not in self.ExcludedPanels:
                panel_Names.append(dockWidget.objectName())
        panel_Names.sort()                

        # Store the toolbar names
        Toolbar_Names = workBench.listToolbars()  
            
        # Clear the toolbars and panels
        for child in MenuBar.findChildren(QMenu):            
            if child.objectName() == "&View":                
                for subChild in child.actions():
                    if subChild.text() == "&Toolbars":
                        if subChild.menu() is not None:
                            subChild.menu().deleteLater()
                    if subChild.objectName() == "Std_DockViewMenu":
                        subChild.menu().deleteLater()

        # Re-create new menu with the toolbars and panels but with custom actions
        # 
        # Find the empty toolbars menu and panel menu
        for child in MenuBar.findChildren(QMenu):
            if child.objectName() == "&View":                
                for subChild in child.actions():
                    if subChild.text() == "&Toolbars":
                        ToolBar_Menu = subChild
                    if subChild.objectName() == "Std_DockViewMenu":
                        Panel_Menu = subChild
        # Fill the panel menu with actions
        if Panel_Menu is not None:                      
            menu = StayOpenMenu(mw)
            for Panel_Name in panel_Names:
                Action = self.createAction_DockWidget(Panel_Name, menu)
                menu.addAction(Action)
                
            # Add the menu
            Panel_Menu.setMenu(menu)
        
        # Fill the toolbar menu with actions
        if ToolBar_Menu is not None:                          
            menu = StayOpenMenu(mw)
            for Toolbar_Name in Toolbar_Names:
                Action = self.createAction_ToolBar(Toolbar_Name, menu)
                menu.addAction(Action)
                
            # Add a separator 
            menu.addSeparator()
            
            # Add a lock toolbars action
            LockToolbars_Action = QAction(translate("FreeCAD Ribbon", "Lock all toolbars"), menu)
            LockToolbars_Action.setObjectName("LockToolbars")
            LockToolbars_Action.setCheckable(True)
            # Check if all toolbars are locked
            LockToolbars_Action.setChecked(False)
            listToolBars = mw.findChildren(QToolBar)
            Locked = True
            for toolbar in listToolBars:
                if toolbar.isMovable() is False:
                    Locked = False
                    break
            LockToolbars_Action.setChecked(not Locked)
            # Connect the checkstate slot
            LockToolbars_Action.toggled.connect(lambda e: self.LockToolbars(e))
            self.toolbarsLocked = LockToolbars_Action.isChecked()
            # Add the action
            menu.addAction(LockToolbars_Action)
            
            # Add the customize action for FreeCAD
            cmd = Gui.Command.get("Std_DlgCustomize")
            FC_Customise_Action = cmd.getAction()[0]
            menu.addAction(FC_Customise_Action)

            # Add the menu
            ToolBar_Menu.setMenu(menu)
            
        # Lock the toolbars by default
        self.LockToolbars(True)

        # Set the statusbar
        statusBar = mw.statusBar()            
        if "ToolBarStates" in self.ribbonStructure and statusBar.objectName() in self.ribbonStructure["ToolBarStates"]:
            preferences = App.ParamGet("User parameter:BaseApp/Preferences/MainWindow")
            if bool(self.ribbonStructure["ToolBarStates"][statusBar.objectName()][0]) is True:          
                preferences.SetBool("StatusBar", True)
                App.saveParameter()
                statusBar.show()
            if bool(self.ribbonStructure["ToolBarStates"][statusBar.objectName()][0]) is False:
                preferences.SetBool("StatusBar", False)
                App.saveParameter()
                statusBar.close()

        # if you on macOS, add the ribbon menus to the menubar
        if platform.system().lower() == "darwin":
            for action in MenuBar.actions():
                if action.text() == translate("FreeCAD Ribbon", "Ribbon UI"):
                    MenuBar.removeAction(action)
                    break

            beforeAction = None
            for child in MenuBar.children():
                if child.objectName() == "&Windows":
                    beforeAction = child.menuAction()
                    Menu = self.RibbonMenu
                    Menu.setTitle(translate("FreeCAD Ribbon", "Ribbon UI"))
                    MenuBar.insertMenu(beforeAction, self.RibbonMenu)
                    # Remove the menu from the Ribbon Application Menu
                    for action in ApplictionMenu.actions():
                        if action.text() == translate("FreeCAD Ribbon", "Ribbon UI"):
                            ApplictionMenu.removeAction(action)
                            break

        # if you are on a developer version, add a label
        if self.DeveloperVersion != "":
            ApplictionMenu.addSeparator()
            color = StyleMapping_Ribbon.ReturnStyleItem("DevelopColor")
            Label = QLabel()
            Label.setText("Development version")
            Label.setStyleSheet(
                f"color: {color};border: 1px solid {color};border-radius: 2px;"
            )
            ApplictionMenu.addWidget(Label)
        # if there is an update, add a button that opens the addon manager
        if self.UpdateVersion != "" and self.DeveloperVersion == "":
            ApplictionMenu.addSeparator()
            color = StyleMapping_Ribbon.ReturnStyleItem("UpdateColor")
            Button = QToolButton()
            Button.setText(translate("FreeCAD Ribbon", "Update available"))
            Button.setStyleSheet(
                "QToolButton{"
                + f"color: {color};border: 1px solid {color};border-radius: 2px;background: none"
                + "}QToolButton:hover{background-color: "
                + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                + ";}"
            )

            def OpenAddOnManager():
                Gui.runCommand("Std_AddonMgr", 0)

            Button.clicked.connect(OpenAddOnManager)
            ApplictionMenu.addWidget(Button)

        return

    # Function to create the extra menus on the right toolbar
    def CreateMenus(self):
        self.SettingsMenu.setToolTipsVisible(True)
        self.HelpMenu.setToolTipsVisible(True)
        
        CustomizeIcon = QIcon()
        PreferencesIcon = QIcon()
        # Get the freecad preference button
        editMenu = mw.findChildren(QMenu, "&Edit")[0]
        for action in editMenu.actions():
            if action.objectName() == "Std_DlgPreferences":                
                preferenceButton_FreeCAD = action
                PreferencesIcon = action.icon()
                # Change the text to make clear that it is the FreeCAD preference page
                preferenceButton_FreeCAD.setText("FreeCAD " + preferenceButton_FreeCAD.text())
                self.SettingsMenu.addAction(preferenceButton_FreeCAD)
        # Get the customize button from FreeCAD
        toolsMenu = mw.findChildren(QMenu, "&Tools")[0]
        for action in toolsMenu.actions():
            if action.objectName() == "Std_DlgCustomize":
                CustomizeButton_FreeCAD = action
                CustomizeIcon = action.icon()
                # Change the text to make clear that it is the FreeCAD preference page
                CustomizeButton_FreeCAD.setText("FreeCAD " + CustomizeButton_FreeCAD.text())
                self.SettingsMenu.addAction(CustomizeButton_FreeCAD)
        
        # Add a separator
        self.SettingsMenu.addSeparator()
        
        # Add a save and restore button
        try:
            toolsMenu = mw.findChildren(QMenu, "&Tools")[0]
            for action in toolsMenu.actions():
                if action.objectName() == "SaveAndRestore":
                    self.SettingsMenu.addAction(action)
                    break
        except Exception:
            pass             

        # Add a separator
        self.SettingsMenu.addSeparator()   
        
        # Add a customize button to enter the customize enviroment if Beta functions are enabled
        if Parameters.BETA_FUNCTIONS_ENABLED:
            self.BetaFunctionsEnabled = True
            self.CustomizeRibbonButton = self.SettingsMenu.addAction(translate("FreeCAD Ribbon", "Ribbon Customize"))
            self.CustomizeRibbonButton.setIcon(CustomizeIcon)
            self.CustomizeRibbonButton.setObjectName("CustomizeRibbon")
            self.CustomizeRibbonButton.setToolTip(f'<b>{translate("FreeCAD Ribbon", "Customize ribbon")}</b><br></br>{translate("FreeCAD Ribbon", "Enter the customize environment")}')
            self.CustomizeRibbonButton.triggered.connect(lambda: self.handleContextMenuAction("Start"))
            ShortcutKey = "Alt+L"
            try:
                CustomShortCuts = App.ParamGet(
                    "User parameter:BaseApp/Preferences/Shortcut"
                )
                if "Ribbon_Layout" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Layout") != "":
                    ShortcutKey = CustomShortCuts.GetString("Ribbon_Layout")
            except Exception:
                pass
            if ShortcutKey != "" and ShortcutKey is not None:
                self.CustomizeRibbonButton.setShortcut(ShortcutKey)
                self.LayoutMenuShortCut = ShortcutKey 
                self.CustomizeRibbonButton.setToolTip(f'<b>{translate("FreeCAD Ribbon", "Customize ribbon")}</b><br></br>{translate("FreeCAD Ribbon", "Enter the customize environment")}<br></br><i>({ShortcutKey})</i>')  
        
        # Add the ribbon design button (Legacy)
        self.DesignButton = self.SettingsMenu.addAction(translate("FreeCAD Ribbon", "Ribbon Customize"))
        self.DesignButton.setObjectName("RibbonLayout")
        if Parameters.BETA_FUNCTIONS_ENABLED:
            self.DesignButton.setText(translate("FreeCAD Ribbon", "Ribbon Customize (Legacy)"))
            self.DesignButton.setIcon(QIcon())
        else:
            self.DesignButton.setIcon(CustomizeIcon)
        self.DesignButton.setToolTip(f'<b>{translate("FreeCAD Ribbon", "Ribbon Customize")}</b><br></br>{translate("FreeCAD Ribbon", "Design the ribbon to your preference")}<br></br><i>(Legacy)</i>')
        self.DesignButton.triggered.connect(self.loadDesignMenu)
        if not self.BetaFunctionsEnabled:
            ShortcutKey = "Alt+L"
            try:
                CustomShortCuts = App.ParamGet(
                    "User parameter:BaseApp/Preferences/Shortcut"
                )
                if "Ribbon_Layout" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Layout") != "":
                    ShortcutKey = CustomShortCuts.GetString("Ribbon_Layout")
            except Exception:
                pass
            if ShortcutKey != "" and ShortcutKey is not None:
                self.DesignButton.setShortcut(ShortcutKey)
                self.LayoutMenuShortCut = ShortcutKey
                self.DesignButton.setToolTip(f'<b>{translate("FreeCAD Ribbon", "Customize ribbon")}</b><br></br>{translate("FreeCAD Ribbon", "Design the ribbon to your preference")}<br></br><i>({ShortcutKey})</i><br></br>(Legacy)')   
            
        # Add the preference button
        PreferenceButton = self.SettingsMenu.addAction(
            translate("FreeCAD Ribbon", "Ribbon Preferences")
        )     
        PreferenceButton.setIcon(PreferencesIcon)   
        PreferenceButton.setToolTip(f'<b>{translate("FreeCAD Ribbon", "Ribbon preferences")}</b><br></br>{translate("FreeCAD Ribbon", "Set preferences for the Ribbon UI")}')
        PreferenceButton.setMenuRole(QAction.MenuRole.NoRole)
        PreferenceButton.triggered.connect(self.loadSettingsMenu)
        ShortcutKey = "Alt+P"
        try:
            CustomShortCuts = App.ParamGet(
                "User parameter:BaseApp/Preferences/Shortcut"
            )
            if "Ribbon_Preferences" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Preferences") != "":
                ShortcutKey = CustomShortCuts.GetString("Ribbon_Preferences")
        except Exception:
            pass
        if ShortcutKey != "" and ShortcutKey is not None:
            PreferenceButton.setShortcut(ShortcutKey)
            PreferenceButton.setToolTip(f'<b>{translate("FreeCAD Ribbon", "Ribbon preferences")}</b><br></br>{translate("FreeCAD Ribbon", "Set preferences for the Ribbon UI")}<br></br><i>({ShortcutKey})</i>')
        
        # Add the repair menu
        RepairMenu: QMenu = self.SettingsMenu.addMenu(
            translate("FreeCAD Ribbon", "Ribbon Repair functions...")
        )
        UpdateRibbonStructure = RepairMenu.addAction(translate("FreeCAD Ribbon", "Repair the Ribbon layout file"))
        UpdateRibbonStructure.triggered.connect(lambda: self.ConvertRibbonStructure(checkFCVersion=False, RestartFreeCAD=True))
        RestoreLayout = RepairMenu.addAction(translate("FreeCAD Ribbon", "Restore a Ribbon layout"))
        RestoreLayout.triggered.connect(self.RestoreJson)
        RepairMenu.addSeparator()
        OpenBackupFolder = RepairMenu.addAction(translate("FreeCAD Ribbon", "Open the backup directory"))
        # If the backup folder doesn't exists, create it
        if os.path.exists(Parameters.BACKUP_LOCATION) is False:
            os.makedirs(Parameters.BACKUP_LOCATION)
        OpenBackupFolder.triggered.connect(lambda: StandardFunctions.OpenDirectory(Parameters.BACKUP_LOCATION))
        
        # Add the script submenu with items
        ScriptDir = os.path.join(ConfigDirectory, "Scripts")
        if os.path.exists(ScriptDir) is False:
            if os.path.exists(os.path.join(os.path.dirname(__file__), "Scripts")):
                shutil.copytree(os.path.join(os.path.dirname(__file__), "Scripts"), os.path.join(ConfigDirectory, "Scripts"))
        if os.path.exists(ScriptDir) is True:
            ListScripts = os.listdir(ScriptDir)
            ListScripts.sort()
            if len(ListScripts) > 0:
                ScriptButtonMenu = self.SettingsMenu.addMenu(translate("FreeCAD Ribbon", "Ribbon Scripts..."))
                # ScriptButtonMenu.setToolTip(translate("FreeCAD Ribbon", "<b>Ribbon Scripts</b><br></br><i>Scripts to help setup the ribbon.</i><br></br>"))
                ScriptButtonMenu.setToolTipsVisible(True)
                for i in range(len(ListScripts)):
                    ScriptButtonMenu.addAction(
                        ListScripts[i],
                        lambda i=i + 1: self.LoadMarcoFreeCAD(ListScripts[i - 1]),
                    )
                ScriptButtonMenu.addSeparator()
                # If the script folder doesn't exists, create it
                if os.path.exists(ScriptDir) is False:
                    os.makedirs(ScriptDir)
                OpenScriptFolder = ScriptButtonMenu.addAction(translate("FreeCAD Ribbon", "Open the script directory"))
                OpenScriptFolder.triggered.connect(lambda: StandardFunctions.OpenDirectory(ScriptDir))
                

        # Create a help menu
        MenuBar = mw.menuBar()
        self.HelpMenu = QMenu(self)
        self.HelpMenu.setToolTipsVisible(True)
        # Get the icons
        HelpIcon = QIcon()
        AboutIcon = Gui.getIcon("freecad")
        # A variable for the menu actions
        actions = [QAction()]

        # Get the standard help menu from FreeCAD
        for action in MenuBar.children():
            if action.objectName() == "&Help":
                actions = action.actions()
                # # change help to FreeCAD help
                # actions[0].setText(translate("FreeCAD Ribbon", "FreeCAD Help"))
                self.HelpMenu.addActions(actions)
                # Store the help icon for the Ribbon help
                HelpIcon = Gui.getIcon("help-browser")
                # Remove the menu from the Ribbon Application Menu
                MenuBar.removeAction(action.menuAction())
                
        # Add a button to restart FC with logging enabled
        #
        RestartFC = self.HelpMenu.addAction(translate("FreeCAD Ribbon", "Restart FreeCAD with logging"))
        RestartFC.setIcon(self.ReturnCommandIcon("Std_RestartInSafeMode"))
        RestartFC.setToolTip(f'<b>{translate("FreeCAD Ribbon", "Restart FreeCAD with logging")}</b><br></br>{translate("FreeCAD Ribbon", "Restart FreeCAD with logging enabled. Usefull for debugging purposes.")}')
        RestartFC.triggered.connect(lambda: StandardFunctions.restart_freecad(True))
        # Get the before action
        beforeAction = None
        for action in self.HelpMenu.actions():
            if action.data() == "Std_RestartInSafeMode":
                beforeAction = action
        if beforeAction is not None:
            self.HelpMenu.insertAction(beforeAction, RestartFC)
        # When a logfile is present, add a button to open it
        args = QApplication.arguments()[1:]
        if os.path.exists(os.path.join(App.getUserAppDataDir(), "FreeCAD.log")) and "-l" in args:
            OpenLog = self.HelpMenu.addAction(translate("FreeCAD Ribbon", "Open log"))
            OpenLog.setIcon(self.ReturnCommandIcon("Std_SceneInspector"))
            OpenLog.setToolTip(f'<b>{translate("FreeCAD Ribbon", "Open log")}</b><br></br>{translate("FreeCAD Ribbon", "Open the logfile for this session.")}')
            OpenLog.triggered.connect(lambda: StandardFunctions.OpenFile(os.path.join(App.getUserAppDataDir(), "FreeCAD.log")))
            # Get the before action
            beforeAction = None
            for action in self.HelpMenu.actions():
                if action.data() == "Std_RestartInSafeMode":
                    beforeAction = action
            if beforeAction is not None:
                self.HelpMenu.insertAction(beforeAction, OpenLog)      
        # Add a section for the RibbonUI with Ribbon about, Ribbon help and what's new
        #
        self.HelpMenu.addSeparator()        
        # Add the ribbon helpbuttons under the FreeCAD buttons
        RibbonHelpButton = self.HelpMenu.addAction(translate("FreeCAD Ribbon", "Ribbon help"))
        RibbonHelpButton.setToolTip(f'<b>Ribbon help</b><br></br>{translate("FreeCAD Ribbon", "Opens the wiki for the Ribbon in your browser")}')
        RibbonHelpButton.setIcon(HelpIcon)
        RibbonHelpButton.triggered.connect(self.on_RibbonHelpButton_clicked)
        
        # Create the what's new button
        WhatsNewButton_Ribbon = self.HelpMenu.addAction(
            translate("FreeCAD Ribbon", "What is new?")
        )
        WhatsNewButton_Ribbon.setToolTip(f'<b>What is new</b><br></br>{translate("FreeCAD Ribbon", "shows the change log for the Ribbon in your browser")}')
        WhatsNewButton_Ribbon.setIcon(QIcon(os.path.join(pathIcons ,StyleMapping_Ribbon.ReturnIcons_ThemeEditor()["WhatsNew"])))
        WhatsNewButton_Ribbon.triggered.connect(self.on_WhatsNewButton_clicked)
        
        # Create the ribbon about button
        AboutButton_Ribbon = self.HelpMenu.addAction(translate("FreeCAD Ribbon", "About RibbonUI ") + self.LatestVersion)
        AboutButton_Ribbon.setIcon(AboutIcon)
        AboutButton_Ribbon.triggered.connect(self.on_AboutButton_clicked)

        # add a settings button with menu
        stylesheet_tooltip = (
            """QToolTip {
            background-color: #FFFFE1;
            color: black;
            border: black solid 1px;
            border-radius: 2px;
            }""")
        self.SettingsMenu.setStyleSheet(self.SettingsMenu.styleSheet() + stylesheet_tooltip)
        self.HelpMenu.setStyleSheet(self.HelpMenu.styleSheet() + stylesheet_tooltip)
        
        return
            
    # Functions to create an action for the panel menu
    def createAction_DockWidget(self, DockWidgetName, parent):
        # Define a checkbox
        Action = QWidgetAction(parent)     
        Action.setObjectName(DockWidgetName)           
        button = QCheckBox()
        button.setObjectName(DockWidgetName)
        button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))
        Font = QFont()
        Font.setPixelSize(Parameters.FONTSIZE_MENUS)
        button.setFont(Font)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        button.setText(DockWidgetName)
        
        # Set the checkstate
        listDockWidgets = mw.findChildren(QDockWidget)
        for dockWidget in listDockWidgets:
            if dockWidget.objectName() == DockWidgetName:
                try:
                    button.setChecked(dockWidget.isVisible())
                except Exception:
                    pass

        # Connect the action
        button.clicked.connect(lambda x: self.HandleDockWidget(DockWidgetName, x))
        # Add the widget to the widget action
        Action.setDefaultWidget(button)       
        return Action
    
    def HandleDockWidget(self, dockWidget_Name, Checked = False, skipChecked=False):
        if self.ribbonStructure is None:
            return
        
        for dockWidget in mw.findChildren(QDockWidget):                                    
            if dockWidget.objectName() == dockWidget_Name:
                dockWidget_Area = mw.dockWidgetArea(dockWidget)
                MenuBar = mw.menuBar()
                
                if Checked is True:
                    dockWidget.show()
                    if dockWidget.objectName() == "Ribbon" and dockWidget.isVisible() is True:
                        MenuBar.setVisible(False)
                else:
                    dockWidget.close()
                    if dockWidget.objectName() == "Ribbon" and dockWidget.isVisible() is False:
                        MenuBar.setVisible(True)
                
                # If not present, add a dict for the toolbar states to the ribbonstructure.json
                Standard_Functions_Ribbon.add_keys_nested_dict(self.ribbonStructure, ["PanelStates", dockWidget_Name], endEmpty=True)               
                
                if dockWidget_Area == Qt.DockWidgetArea.LeftDockWidgetArea:
                    self.ribbonStructure["PanelStates"][dockWidget_Name] = [dockWidget.isVisible(), "Left"]
                if dockWidget_Area == Qt.DockWidgetArea.RightDockWidgetArea:
                    self.ribbonStructure["PanelStates"][dockWidget_Name] = [dockWidget.isVisible(), "Right"]
                if dockWidget_Area == Qt.DockWidgetArea.BottomDockWidgetArea:
                    self.ribbonStructure["PanelStates"][dockWidget_Name] = [dockWidget.isVisible(), "Bottom"]
                if dockWidget_Area == Qt.DockWidgetArea.TopDockWidgetArea:
                    self.ribbonStructure["PanelStates"][dockWidget_Name] = [dockWidget.isVisible(), "Top"]
                break
        return
    
     # Function to create an action for a menu
    
    # Functions to create an action for the toolbar menu
    def createAction_ToolBar(self, toolbarName, parent):
        # Define a checkbox
        Action = QWidgetAction(parent)   
        Action.setObjectName(toolbarName)             
        button = QCheckBox()
        button.setObjectName(toolbarName)
        button.setStyleSheet(StyleMapping_Ribbon.ReturnStyleSheet("checkbox"))
        Font = QFont()
        Font.setPixelSize(Parameters.FONTSIZE_MENUS)
        button.setFont(Font)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        button.setText(toolbarName)

        # Set the checkstate
        listToolBars = mw.findChildren(QToolBar)
        for toolbar in listToolBars:
            if toolbar.objectName() == toolbarName:
                try:
                    if "ToolBarStates" in self.ribbonStructure:
                        if toolbarName in self.ribbonStructure["ToolBarStates"]:
                            Checked = bool(self.ribbonStructure["ToolBarStates"][toolbarName][0])
                            button.setChecked(Checked)  
                            # toolbar.setVisible(Checked)                   
                    else:
                        if toolbar.isVisible():
                            button.setChecked(True)
                        else:
                            button.setChecked(False)
                except Exception:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    pass
        
        # Connect the action
        button.clicked.connect(lambda x: self.HandleToolbar(toolbarName, x))
        # Add the widget to the widget action
        Action.setDefaultWidget(button)       
        return Action 

    def HandleToolbar(self, toolbarName, Checked = False):
        if self.ribbonStructure is None:
            return
        
        listToolBars = mw.findChildren(QToolBar)
        for toolbar in listToolBars:
            if toolbar.objectName() == toolbarName:
                # If not present, add a dict for the toolbar states to the ribbonstructure.json
                Standard_Functions_Ribbon.add_keys_nested_dict(self.ribbonStructure, ["ToolBarStates", toolbarName], endEmpty=True)
                # Get the stored location, if present
                Location = "Bottom"
                try:
                    if "ToolBarStates" in self.ribbonStructure and toolbarName in self.ribbonStructure["ToolBarStates"]:
                        Location = self.ribbonStructure["ToolBarStates"][toolbarName][1]
                except Exception:
                    pass
                ToolBarArea = mw.toolBarArea(toolbar)
                if ToolBarArea != Qt.ToolBarArea.BottomToolBarArea and ToolBarArea !=  Qt.ToolBarArea.LeftToolBarArea and ToolBarArea != Qt.ToolBarArea.RightToolBarArea:
                    ToolBarArea = Qt.ToolBarArea.BottomToolBarArea
                if Location == "Left":
                    ToolBarArea = Qt.ToolBarArea.LeftToolBarArea
                if Location == "Right":
                    ToolBarArea = Qt.ToolBarArea.RightToolBarArea
                
                # if CheckState is Qt.CheckState.Checked:
                if Checked is True:
                    # Set the toolbar floatable and movable
                    toolbar.setFloatable(False)
                    # Set the allowed areas
                    toolbar.setAllowedAreas(Qt.ToolBarArea.LeftToolBarArea| Qt.ToolBarArea.RightToolBarArea| Qt.ToolBarArea.BottomToolBarArea)

                    # Remove the toolbar first.
                    mw.removeToolBar(toolbar)
                    # Add the toolbar again. But now only in one of the allowed areas                    
                    mw.addToolBar(ToolBarArea ,toolbar)
                    # set the size
                    size = QSize()
                    height = App.ParamGet("User parameter:BaseApp/Preferences/General/").GetInt("ToolbarIconSize")                 
                    for item in self.ToolBarsToHide:
                        if item[0] == toolbar.objectName():
                            width = max(item[1],0)
                            height = max(item[2],0)
                            size = QSize(width, height)
                            toolbar.setMinimumSize(size)
                            toolbar.setMaximumSize(16777215, height*3.7795275591) # convert height from mm to pixel
                            
                            # Write the location and state to the ribbon structure
                            if mw.toolBarArea(toolbar) == Qt.ToolBarArea.LeftToolBarArea:
                                Location = "Left"
                            if mw.toolBarArea(toolbar) == Qt.ToolBarArea.RightToolBarArea:
                                Location = "Right"
                            self.ribbonStructure["ToolBarStates"][toolbarName] = [True, Location]
                            break
                    # make sure the toolbar is visible
                    toolbar.setVisible(Checked) 
                else:                    
                    self.ribbonStructure["ToolBarStates"][toolbarName] = [False, Location]                    
                    toolbar.close()
                    
        return
    
    def LockToolbars(self, Locked=True):
        listToolBars = mw.findChildren(QToolBar)
        for toolbar in listToolBars:
            toolbar.setMovable(not Locked)
        return
        
    # Function for loading the design menu
    def loadDesignMenu(self):
        # Set the wait cursor
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        QApplication.processEvents(QEventLoop.ProcessEventsFlag.AllEvents)
        
        # If there is already a form, return
        if mw.findChild(QDockWidget, "RibbonLayout") is not None:
            return
                
        DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
        if os.path.exists(DataFile) is False:
            Question = translate(
                "FreeCAD Ribbon", 
                "a data file must be generated first!\nDo you want to create one now?\n",
            )
            Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
            if Answer == "yes":
                CacheFunctions.CreateCache(RestartFreeCAD=True)
                DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
            else:
                return
        
        if os.path.exists(DataFile) is True:    
            with QScopedCursorOverride():                       
                # Get the form
                Dialog = LoadDesign_Ribbon.LoadDialog(self.List_CommandIcons, self.ribbonStructure, mw)
                if Parameters.DOCKED_DIALOGS is False:
                    # Show the form
                    Dialog.form.show()
                else:
                    RibbonLayoutDock = QDockWidget()
                    # set the name of the object and the window title
                    RibbonLayoutDock.setObjectName("RibbonLayout")
                    RibbonLayoutDock.setWindowTitle("Ribbon Layout")
                    RibbonLayoutDock.setContentsMargins(0, 0, 0, 0)
                    RibbonLayoutDock.setWidget(Dialog.form)
                    # Set the allowed areas to dock
                    RibbonLayoutDock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea|Qt.DockWidgetArea.RightDockWidgetArea)
                    # Add the custom context menu for dockwidgets
                    RibbonLayoutDock.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
                    RibbonLayoutDock.customContextMenuRequested.connect(lambda pos: self.contextMenu_Panels_ToolBars(pos))
                    # Add the dockwidget
                    mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, RibbonLayoutDock, Qt.Orientation.Horizontal)
        
        # Restore the cursor
        while QApplication.overrideCursor() is not None:
            QApplication.restoreOverrideCursor()
        return

    # Function for loading the settings menu
    def loadSettingsMenu(self):
        # If there is already a form, return
        if mw.findChild(QDockWidget, "RibbonSettings") is not None:
            return

        with QScopedCursorOverride():   
            # Get the form
            Dialog = None
            if len(mw.findChildren(object, "SettingsDialog")) == 0:
                Dialog = LoadSettings_Ribbon.LoadDialog(mw).form
            if len(mw.findChildren(object, "SettingsDialog")) > 0:
                Dialog = mw.findChildren(object, "SettingsDialog")[0]
            if Parameters.DOCKED_DIALOGS is False:
                # Show the form
                Dialog.show()
            else:
                RibbonLayoutDock = QDockWidget(mw)
                # set the name of the object and the window title
                RibbonLayoutDock.setObjectName("RibbonSettings")
                RibbonLayoutDock.setWindowTitle("Ribbon Preferences")
                RibbonLayoutDock.setContentsMargins(0, 0, 0, 0)
                RibbonLayoutDock.setWidget(Dialog.form)
                # Set the allowed areas to dock
                RibbonLayoutDock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea|Qt.DockWidgetArea.RightDockWidgetArea)
                # Add the custom context menu for dockwidgets
                RibbonLayoutDock.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
                RibbonLayoutDock.customContextMenuRequested.connect(lambda pos: self.contextMenu_Panels_ToolBars(pos))
                # Add the dockwidget
                mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, RibbonLayoutDock, Qt.Orientation.Horizontal)

        return
    
    # Function for loading the settings menu
    def loadTabGroupDialog(self):        
        with QScopedCursorOverride():   
            # Get the form
            if len(mw.findChildren(object, "TabGroupDialog")) == 0:
                self.TabGroupDialog = LoadTabGroupDialog.LoadDialog(mw).form
            if len(mw.findChildren(object, "TabGroupDialog")) > 0:
                self.TabGroupDialog = mw.findChildren(object, "TabGroupDialog")[0]
            if Parameters.DOCKED_DIALOGS is False:
                # Show the form
                self.TabGroupDialog.show()
            else:
                RibbonLayoutDock = QDockWidget(mw)
                # set the name of the object and the window title
                RibbonLayoutDock.setObjectName("TabGroupDialog")
                RibbonLayoutDock.setWindowTitle("Create or update TabGroups")
                RibbonLayoutDock.setContentsMargins(0, 0, 0, 0)
                RibbonLayoutDock.setWidget(self.TabGroupDialog.form)
                # Set the allowed areas to dock
                RibbonLayoutDock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea|Qt.DockWidgetArea.RightDockWidgetArea)
                # Add the custom context menu for dockwidgets
                RibbonLayoutDock.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
                RibbonLayoutDock.customContextMenuRequested.connect(lambda pos: self.contextMenu_Panels_ToolBars(pos))
                # Add the dockwidget
                mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, RibbonLayoutDock, Qt.Orientation.Horizontal)
        return

    # Build the panels from active workbench
    def buildPanels(self, Dict: dict):
        if bool(Dict) is False:
            Dict = self.ribbonStructure
        
        # Get the active workbench and get its name
        #
        workbenchTitle = self.tabBar().tabText(self.tabBar().currentIndex())
        workbenchName = ""
        try:
            workbenchName = self.currentCategory().objectName()
            tabName = workbenchTitle
        except:
            pass
        if workbenchName is None or workbenchName == "":
            return
        
        # # check if the panel is already loaded. If so exit this function        
        # if tabName in self.isWbLoaded and (self.isWbLoaded[tabName] or tabName == ""):
        #     return

        workbench = Gui.getWorkbench(workbenchName)
        # Get the list of toolbars from the active workbench
        ListToolbars: list = workbench.listToolbars()
        # Get custom toolbars that are created in the toolbar environment and add them to the list of toolbars
        CustomToolbars = self.List_ReturnCustomToolbars()
        for CustomToolbar in CustomToolbars:
            # Check if a toolbar with the same name already exists
            isInList = False
            for ListItem in ListToolbars:
                if ListItem == CustomToolbar[0]:
                    isInList = True
            # if the toolbar doesn't exist yet and is part of this workbench, add it.
            if CustomToolbar[1] == workbenchName and isInList is False:
                ListToolbars.append(CustomToolbar[0])
        # Get the global custom toolbars that are created in the toolbar environment and add them to the list of toolbars
        CustomToolbars_Global = self.List_ReturnCustomToolbars_Global()
        for CustomToolbar in CustomToolbars_Global:
            ListToolbars.append(CustomToolbar[0])

        # Get the custom panels and add them to the list of toolbars
        try:
            if workbenchName in Dict["customToolbars"]:
                for customPanel in Dict["customToolbars"][workbenchName]:
                    ListToolbars.append(customPanel)

                    # remove the original toolbars from the list
                    Commands = Dict["customToolbars"][workbenchName][customPanel]["commands"]
                    for Command in Commands:
                        try:
                            OriginalToolbar = Dict["customToolbars"][workbenchName][customPanel]["commands"][Command]

                            # ignore cases to prevent issues with different versions of FreeCAD
                            for item in ListToolbars:
                                if OriginalToolbar.lower() == item.lower():
                                    OriginalToolbar = item
                            if OriginalToolbar in ListToolbars:
                                ListToolbars.remove(OriginalToolbar)
                        except:
                            if Parameters.DEBUG_MODE:
                                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                            continue
        except:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            pass

        # Add the new panels to the toolbar list
        try:
            for WorkBenchItem in Dict["newPanels"]:
                if WorkBenchItem == "Global":
                    for Panel in Dict["newPanels"][WorkBenchItem]:
                        ListToolbars.append(Panel)
        except Exception:
            pass
        try:
            if workbenchName in Dict["workbenches"] and "toolbars" in Dict["workbenches"][workbenchName]:
                for panelName in Dict["workbenches"][workbenchName]["toolbars"]:
                    if panelName.endswith("_newPanel"):
                        ListToolbars.append(panelName)
        except Exception:
            pass

        try:
            # Get the order of toolbars
            ToolbarOrder: list = Dict["workbenches"][workbenchName]["toolbars"]["order"]
            
            # Sort the list of toolbars according the toolbar order
            def SortToolbars(toolbar):
                if toolbar == "":
                    return -1

                position = None
                try:
                    position = ToolbarOrder.index(toolbar)
                except ValueError:
                    position = 999999
                    if (toolbar.endswith("_custom") or toolbar.endswith("_newPanel")) and toolbar not in ToolbarOrder:
                        if Parameters.DEFAULT_PANEL_POSITION_CUSTOM == "Right":
                            position = 999999
                        else:
                            position = 0
                return position
            
            ListToolbars.sort(key=SortToolbars)
        except Exception:
            pass
                   
        for toolbar in ListToolbars:
            # Make sure that a old newPanel is not added
            if "newPanels" in Dict and "_newPanel" in toolbar:
                skip = True
                if "Global" in Dict["newPanels"] and toolbar in Dict["newPanels"]["Global"]:
                    skip = False
                if workbenchName in Dict["newPanels"] and toolbar in Dict["newPanels"][workbenchName]:
                    skip = False
                if skip is True:
                    continue
                
            # If the panel must be ignored, skip it   
            Skip = False
            if "ignoredToolbars" in Dict:
                for ToolbarToIgnore in Dict["ignoredToolbars"]:
                    if toolbar.lower() == ToolbarToIgnore.lower():
                        Skip = True
                if toolbar == "" or Skip is True:
                    continue
                # If the panel already exists, skip it
                if toolbar in self.currentCategory().panels().keys():
                    continue
                
                # Create the panel based on the toolbars
                panel = self.CreatePanel(workbenchName=workbenchName, panelName=toolbar, addPanel=True, Dict=Dict, UpdateDict=False)
                if panel is None:
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI:\n{toolbar} resulted in an empty panel", 'Warning')
                    continue
                # Hide the panel if stated in the ribbon structure
                if workbenchName in Dict["workbenches"] and "toolbars" in Dict["workbenches"][workbenchName]:
                    if panel.objectName() in Dict["workbenches"][workbenchName]["toolbars"]:
                        if "Enabled" in Dict["workbenches"][workbenchName]["toolbars"][panel.objectName()]:
                            Enabled = Dict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["Enabled"]
                            if Enabled is False:
                                self.HiddenPanels.append(panel)
                                panel.hide()

        self.isWbLoaded[workbenchName] = True
        
        # Correct the height of each panel
        for objPanel in self.currentCategory().panels().values():
            self.setPanelProperties(objPanel)

        # Set the previous/next buttons
        category: RibbonCategory = self.currentCategory()
        ScrollLeftButton_Category: RibbonCategoryLayoutButton = category.findChildren(
            RibbonCategoryLayoutButton
        )[0]
        ScrollRightButton_Category: RibbonCategoryLayoutButton = category.findChildren(
            RibbonCategoryLayoutButton
        )[1]
        ScrollLeftButton_Category.setMinimumWidth(self.iconSize * 0.5)
        ScrollRightButton_Category.setMinimumWidth(self.iconSize * 0.5)
        # get the icons
        ScrollLeftButton_Category_Icon = StyleMapping_Ribbon.ReturnStyleItem(
            "ScrollLeftButton_Category"
        )
        ScrollRightButton_Category_Icon = StyleMapping_Ribbon.ReturnStyleItem(
            "ScrollRightButton_Category"
        )
        # Set the icons
        if ScrollLeftButton_Category_Icon is not None:
            ScrollLeftButton_Category.setIcon(ScrollLeftButton_Category_Icon)
        else:
            ScrollLeftButton_Category.setArrowType(Qt.ArrowType.LeftArrow)
        if ScrollRightButton_Category_Icon is not None:
            ScrollRightButton_Category.setIcon(ScrollRightButton_Category_Icon)
        else:
            ScrollRightButton_Category.setArrowType(Qt.ArrowType.RightArrow)
        # Set the heihgt of the buttons
        # ScrollLeftButton_Category.setFixedHeight(Parameters.ICON_SIZE_SMALL * 3)
        # ScrollRightButton_Category.setFixedHeight(Parameters.ICON_SIZE_SMALL * 3)
        # Set the stylesheet
        ScrollLeftButton_Category.setStyleSheet(
            StyleMapping_Ribbon.ReturnStyleSheet("toolbutton")
        )
        ScrollRightButton_Category.setStyleSheet(
            StyleMapping_Ribbon.ReturnStyleSheet("toolbutton")
        )
        # Connect the custom click event
        ScrollLeftButton_Category.mousePressEvent = (
            lambda clickLeft: self.on_ScrollButton_Category_clicked(
                clickLeft, ScrollLeftButton_Category
            )
        )
        ScrollRightButton_Category.mousePressEvent = (
            lambda clickRight: self.on_ScrollButton_Category_clicked(
                clickRight, ScrollRightButton_Category
            )
        )

        # Set the maximum height to a high value to prevent from the ribbon to be clipped off
        category.setMinimumHeight(self.ReturnRibbonHeight(self.PanelHeightOffset))
        category.setMaximumHeight(self.ReturnRibbonHeight(self.PanelHeightOffset))

        # # Add a pin button button to the tabBar in the right bottom corner
        layout: QGridLayout = self.currentCategory()._mainLayout   
        # Set the pinbutton when overlay is disabled        
        pinButton = self.CreatePinButton()
        layout.addWidget(pinButton, 3,3,1,1, Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignBottom)
        # Add the pinButton to a list with all pinbuttons. Needed to set all pin buttons to the same state
        self.pinButtonList.append(pinButton)
        if Parameters.USE_OVERLAY is True: 
             pinButton.setIcon(QIcon())   
             pinButton.setDisabled(True)
             pinButton.setHidden(True)    

        return
    
    # Create a pinbutton to pin or inpin the ribbon
    def CreatePinButton(self):
        # Add a button to enable or disable AutoHide
        pinButton = QToolButton()
        pinButton.setCheckable(True)
        pinButton.setObjectName("pinButton")
        pinButton.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.MinimumExpanding)
        pinButton.setFixedSize(QSize(self.iconSize * 0.6,self.iconSize * 0.6))
        
        # Set the correct icon
        if Parameters.AUTOHIDE_RIBBON is False:
            pinButton.setIcon(StyleMapping_Ribbon.ReturnStyleItem("PinButton_open"))
        else:
            pinButton.setIcon(StyleMapping_Ribbon.ReturnStyleItem("PinButton_closed"))
            
        # Connect the pinbutton with its function
        pinButton.clicked.connect(lambda: self.on_Pin_clicked(pinButton))
        
        # Set the text and objectname
        pinButton.setText(translate("FreeCAD Ribbon", "Pin Ribbon"))
        pinButton.setObjectName("pinButton")
        
        # Set the correct checkstate
        if Parameters.AUTOHIDE_RIBBON is True:
            pinButton.setChecked(False)
        if Parameters.AUTOHIDE_RIBBON is False:
            pinButton.setChecked(True)
        styleSheet_PinButton = StyleMapping_Ribbon.ReturnStyleSheet("toolbutton", "2px")
        pinButton.setStyleSheet(
            styleSheet_PinButton
            + "QToolButton {border: none;}"
            + "QToolButton:checked {background: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
            + ";}"
        )
        
        ShortcutKey = "Alt+T"
        try:
            CustomShortCuts = App.ParamGet(
                "User parameter:BaseApp/Preferences/Shortcut"
            )
            if "Ribbon_Pin" in CustomShortCuts.GetStrings() and CustomShortCuts.GetStrings() != "":
                ShortcutKey = CustomShortCuts.GetString("Ribbon_Pin")
            if ShortcutKey != "" and ShortcutKey is not None:
                pinButton.setShortcut(ShortcutKey)
        except Exception:
            pass
        # Set the tooltip
        pinButton.setToolTip(f'<b>Pin button</b><br></br><i>{translate("FreeCAD Ribbon", "Click to toggle the autohide function on or off")}</i>')
        # If there is a shortcut key assinged, update the tooltip
        if ShortcutKey != "none" or ShortcutKey != "":
            pinButton.setToolTip(f'<b>Pin button</b><br></br><i>{translate("FreeCAD Ribbon", "Click to toggle the autohide function on or off")}</i><br></br>({ShortcutKey})')
                        
        # Store the pinbutton globally
        self.pinButton = pinButton
        
        return pinButton
    # endregion

    # region - Control functions
    def on_AboutButton_clicked(self):
        if len(mw.findChildren(object, "LicenseForm")) == 0:
            Dialog = LoadLicenseForm_Ribbon.LoadDialog(mw)
            Dialog.form.show()
        if len(mw.findChildren(object, "LicenseForm")) > 0:
            Dialog = mw.findChildren(object, "LicenseForm")[0]
            Dialog.show()
        return

    def on_Help_clicked(self):
        self.helpRibbonButton().showMenu()

    def on_RibbonHelpButton_clicked(self):        
        if self.HelpAdress != "" or self.HelpAdress is not None:
            if not self.HelpAdress.endswith("/"):
                self.HelpAdress = self.HelpAdress + "/"

            webbrowser.open(self.HelpAdress, new=2, autoraise=True)
        return

    def on_WhatsNewButton_clicked(self):
        if self.HelpAdress != "" or self.HelpAdress is not None:
            if not self.HelpAdress.endswith("/"):
                self.HelpAdress = self.HelpAdress + "/"

            Adress = self.HelpAdress + """06-‐-What-is-new%3F"""
            webbrowser.open(Adress, new=2, autoraise=True)
        return

    def on_Pin_clicked(self, pinButton = None):
        if Parameters.USE_OVERLAY is False:
            if pinButton is None:
                pinButton = self.currentCategory().findChildren(QToolButton, "pinButton")[0]
            
            if Parameters.AUTOHIDE_RIBBON is False:
                Parameters_Ribbon.Settings.SetBoolSetting("AutoHideRibbon", True)
                Parameters.AUTOHIDE_RIBBON = True

                pinButton.setIcon(StyleMapping_Ribbon.ReturnStyleItem("PinButton_closed"))
                # Set the pin button for all tabs
                for btn in self.pinButtonList:
                    btn.setChecked(False)
                    btn.setIcon(StyleMapping_Ribbon.ReturnStyleItem("PinButton_closed"))

                self.FoldRibbon()
                return
            if Parameters.AUTOHIDE_RIBBON is True:
                self.UnfoldRibbon()

                Parameters_Ribbon.Settings.SetBoolSetting("AutoHideRibbon", False)
                Parameters.AUTOHIDE_RIBBON = False

                pinButton.setIcon(StyleMapping_Ribbon.ReturnStyleItem("PinButton_open"))
                # Set the pin button for all tabs
                for btn in self.pinButtonList:
                    btn.setChecked(True)
                    btn.setIcon(StyleMapping_Ribbon.ReturnStyleItem("PinButton_open"))

                # Make sure that the ribbon remains visible
                self.setRibbonVisible(True)
                return
        return

    def on_ApplicationButton_toggled(self):
        self.applicationOptionButton().showMenu()

    def on_ScrollButton_Category_clicked(self, event, ScrollButton: RibbonCategoryLayoutButton):
        for i in range(Parameters.RIBBON_CLICKSPEED):
            ScrollButton.click()
        return

    def on_ToggleBetaFunctions_toggled(self, switch, event):
        tooltip = self.DesignButton.toolTip()
        DesignButtonText = self.DesignButton.text()
        if Parameters.BETA_FUNCTIONS_ENABLED:    
            if not tooltip.endswith("<br></br>(Legacy)"):
                tooltip = tooltip + "<br></br>(Legacy)"
            if not DesignButtonText.endswith(" (Legacy)"):
                DesignButtonText = DesignButtonText + " (Legacy)"
        else:
            tooltip = tooltip.replace("<br></br>(Legacy)", "")
            DesignButtonText = DesignButtonText.replace(" (Legacy)", "")            
        self.DesignButton.setToolTip(tooltip)
        self.DesignButton.setText(DesignButtonText)

        if event == 2:
            # Write the parameter
            Parameters_Ribbon.Settings.SetBoolSetting("BetaFunctions", True)
            # print a message
            StandardFunctions.Print(translate("FreeCAD Ribbon", "Ribbon UI: Béta functions enabled"))
            Parameters.BETA_FUNCTIONS_ENABLED = True
            
            # Create a backup
            #
            # get the path for the Json file
            JsonFile = Parameters.RIBBON_STRUCTURE_JSON
            # Create a suffix with the date
            Suffix = datetime.now().strftime("%Y%m%d_%H%M%S")
            # Create a backup name
            BackupName = f"RibbonStructure_{Suffix}.json"
            # If the backup folder doesn't exists, create it
            if os.path.exists(pathBackup) is False:
                os.makedirs(pathBackup)
            BackupFile = os.path.join(pathBackup, BackupName)
            # Copy the file
            shutil.copy(JsonFile, BackupFile)
            # Store the status
            self.BetaFunctionsEnabled = Parameters.BETA_FUNCTIONS_ENABLED
            # Update the text of the layout menu button
            if not tooltip.endswith("<br></br>(Legacy)"):
                tooltip = tooltip + "<br></br>(Legacy)"
            if not DesignButtonText.endswith(" (Legacy)"):
                DesignButtonText = DesignButtonText + " (Legacy)"
            self.DesignButton.setToolTip(tooltip)
            self.DesignButton.setText(DesignButtonText)
            # Remove the shortcut
            self.DesignButton.setShortcut("")
            self.DesignButton.setIcon(QIcon())
            
            # Add the Ribbon Customize button if not present
            actions = self.SettingsMenu.actions()
            actionBefore = None
            for i in range(len(actions)):
                action = actions[i]
                if i > 0 and i < len(actions) and action.objectName() == "RibbonLayout":
                    actionBefore = actions[i-1]
                    if actionBefore.isSeparator():
                        self.CustomizeRibbonButton = self.SettingsMenu.addAction(translate("FreeCAD Ribbon", "Ribbon Customize"))
                        self.CustomizeRibbonButton.setIcon(Gui.getIcon("applications-accessories.svg"))
                        self.CustomizeRibbonButton.setObjectName("CustomizeRibbon")
                        self.CustomizeRibbonButton.setToolTip(f'<b>Customize ribbon</b><br></br><i>{translate("FreeCAD Ribbon", "Enter the customize environment")}</i><br></br>')
                        self.CustomizeRibbonButton.triggered.connect(lambda: self.handleContextMenuAction("Start"))
                        self.SettingsMenu.insertAction(action, self.CustomizeRibbonButton)
                        
                        # Add a shortcut to the customizeButton
                        ShortcutKey = "Alt+L"
                        try:
                            CustomShortCuts = App.ParamGet(
                                "User parameter:BaseApp/Preferences/Shortcut"
                            )
                            if "Ribbon_Layout" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Layout") != "":
                                ShortcutKey = CustomShortCuts.GetString("Ribbon_Layout")
                        except Exception:
                            pass
                        if ShortcutKey != "" and ShortcutKey is not None:
                            self.CustomizeRibbonButton.setShortcut(ShortcutKey)
                            self.LayoutMenuShortCut = ShortcutKey    
            return                    

        if event == 0:
            # Write the parameter
            Parameters_Ribbon.Settings.SetBoolSetting("BetaFunctions", False)
            # print a message
            StandardFunctions.Print(translate("FreeCAD Ribbon", "Ribbon UI: Béta functions disabled"))
            Parameters.BETA_FUNCTIONS_ENABLED = False
            # Store the status
            self.BetaFunctionsEnabled = Parameters.BETA_FUNCTIONS_ENABLED
            # Update the text of the layout menu button
            tooltip = tooltip.replace("<br></br>(Legacy)", "")
            DesignButtonText = DesignButtonText.replace(" (Legacy)", "")
            self.DesignButton.setToolTip(tooltip)
            self.DesignButton.setText(DesignButtonText)
            self.DesignButton.setIcon(Gui.getIcon("applications-accessories"))
            # Add a shortcut to the designButton
            ShortcutKey = "Alt+L"
            try:
                CustomShortCuts = App.ParamGet(
                    "User parameter:BaseApp/Preferences/Shortcut"
                )
                if "Ribbon_Layout" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Layout") != "":
                    ShortcutKey = CustomShortCuts.GetString("Ribbon_Layout")
            except Exception:
                pass
            if ShortcutKey != "" and ShortcutKey is not None:
                self.DesignButton.setShortcut(ShortcutKey)
                self.LayoutMenuShortCut = ShortcutKey    
            # Remove the Ribbon Customize button
            actions = self.SettingsMenu.actions()
            for action in actions:
                if action.objectName() == "CustomizeRibbon":
                    action.triggered.disconnect()
                    self.SettingsMenu.removeAction(action)
                    break
            return
        return

    def on_DockWidget_Toggled(self):
        # Get the DockWidget for the ribbon
        ribbonDock = mw.findChild(QDockWidget, "Ribbon")

        if ribbonDock.isFloating():
            # If the DockWidget is floating, dock it
            ribbonDock.setFloating(False)
            # Set an empty titlebar widget. Effectivly hide the titlebar
            ribbonDock.setTitleBarWidget(QWidget())
            # Correct the height of the ribbon
            if self.RibbonHeight > 0:
                ribbonDock.setFixedHeight(self.RibbonHeight)
            return
        
        if ribbonDock.isFloating() is False:
            # If the DockWidget is docked, set it floating
            ribbonDock.setFloating(True)           

            # Increase the ribbon height
            if self.RibbonHeight > 0:
                ribbonDock.setFixedHeight(self.RibbonHeight + self.FloatingTitleBarHeight)
                ribbonDock.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
                mw.setFocusPolicy(Qt.FocusPolicy.NoFocus)                
            # Set a label with title as titlebar widget. This works on all OS
            try:
                ribbonDock.setTitleBarWidget(QLabel("Ribbon", alignment=Qt.AlignmentFlag.AlignCenter))
            except Exception:
                pass
            
                                    
            # Position the dialog in front of FreeCAD
            centerPoint = mw.geometry().center()
            Rectangle = ribbonDock.frameGeometry()
            Rectangle.moveCenter(centerPoint)
            ribbonDock.move(Rectangle.topLeft())
            return
    
    def on_overlayButton_toggled(self):                
        # Get the parameter group
        OverlayParam_Top = App.ParamGet(
            "User parameter:BaseApp/MainWindow/DockWindows/OverlayTop"
        )

        if self.OverlayToggled_Top is False:
            # Create a new string without "Ribbon"       
            newString = OverlayParam_Top.GetString("Widgets").replace("Ribbon,", "")
            # Set the new string in parameters
            OverlayParam_Top.SetString("Widgets",newString)
            App.saveParameter()
            self.OverlayToggled_Top = True
            return True
            
        if self.OverlayToggled_Top is True: 
            # Get the current string, if Ribbon is not in it, add it
            newString = OverlayParam_Top.GetString("Widgets")
            if "Ribbon" not in newString:
                newString = "Ribbon," + newString
                OverlayParam_Top.SetString("Widgets",newString)
            App.saveParameter()
            self.OverlayToggled_Top = False
            return True
        return False
    # endregion

    # region - helper functions
    def hideClassicToolbars(self):
        for toolbar in mw.findChildren(QToolBar):  
            if toolbar == "quickAccessToolBar" or toolbar == "rightToolBar":
                continue 
                      
            parentWidget = toolbar.parentWidget()
            # Find the location stored in the ribbonStructure
            storedLocation = None
            if "ToolBarStates" in self.ribbonStructure and toolbar.objectName() in self.ribbonStructure["ToolBarStates"]:
                storedLocation = self.ribbonStructure["ToolBarStates"][toolbar.objectName()]
                
            toolbar.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Preferred)
            
            # if mw.toolBarArea(toolbar) == Qt.ToolBarArea.TopToolBarArea and storedLocation is not None and storedLocation[1] != "top":
            if mw.toolBarArea(toolbar) == Qt.ToolBarArea.TopToolBarArea:
                toolbar.setHidden(True)
                width = len(toolbar.actions()) * Parameters.ICON_SIZE_SMALL
                # Store the original size
                self.ToolBarsToHide.append([toolbar.objectName(), width, Parameters.ICON_SIZE_SMALL])          
                
                # Set the size to zero
                toolbar.setMinimumSize(0,0)
                toolbar.setMaximumSize(0,0)
            # hide toolbars that are not in the statusBar and show toolbars that are in the statusbar.
            if (
                parentWidget.objectName() == "statusBar"
                or parentWidget.objectName() == "StatusBarArea"
            ):
                toolbar.setEnabled(True)
                toolbar.setVisible(True)
            # Show specific toolbars and go to the next
            if toolbar.objectName() != "" and toolbar.objectName() in [
                self.quickAccessToolBar().objectName(),
                self.rightToolBar().objectName(),
            ]:
                toolbar.setEnabled(True)
                toolbar.setVisible(True)
            if mw.toolBarArea(toolbar) != Qt.ToolBarArea.TopToolBarArea and storedLocation is not None and storedLocation[1] != "top" and storedLocation[0] is True:
                for item in self.ToolBarsToHide:
                    if item[0] == toolbar.objectName():
                        width = max(item[1],0)
                        height = max(item[2],0)
                        size = QSize(width, height)         
                        toolbar.setMinimumSize(size)
                        toolbar.setMaximumSize(16777215, height*3.7795275591) # convert height from mm to pixel
                        toolbar.setIconSize(QSize(Parameters.ICON_SIZE_SMALL, Parameters.ICON_SIZE_SMALL))
                        # make sure the toolbar is visible
                        toolbar.setEnabled(True)
                        toolbar.setVisible(True)
                        
                        # Write the location and state to the ribbon structure
                        Location = "Bottom"
                        if mw.toolBarArea(toolbar) == Qt.ToolBarArea.LeftToolBarArea:
                            Location = "Left"
                        if mw.toolBarArea(toolbar) == Qt.ToolBarArea.RightToolBarArea:
                            Location = "Right"
                        self.ribbonStructure["ToolBarStates"][toolbar.objectName()] = [True, Location]
                        break
        StatusArea = mw.findChildren(QWidget, "StatusBarArea")
        for Widget in StatusArea:
            Widget.show()
        return

    def UnfoldRibbon(self):
        if len(mw.findChildren(QDockWidget, "Ribbon")) > 0:
            TB: QDockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
            if self.RibbonHeight > 0:
                # TB.setFixedHeight(self.RibbonHeight)
                if TB.isFloating():
                    if self.RibbonHeight > 0:
                        TB.setFixedHeight(self.RibbonHeight + self.FloatingTitleBarHeight)
                if TB.isFloating() is False:
                    if self.RibbonHeight > 0:
                        TB.setFixedHeight(self.RibbonHeight)              
        return

    def FoldRibbon(self, Ignore=False):
        if (
            Parameters.AUTOHIDE_RIBBON is True
            and self.isLoaded is True
            and Ignore is False
        ):
            if len(mw.findChildren(QDockWidget, "Ribbon")) > 0:
                TB: QDockWidget = mw.findChildren(QDockWidget, "Ribbon")[0]
                if TB.isFloating():
                    TB.setMinimumHeight(self.RibbonMinimalHeight+self.FloatingTitleBarHeight)
                    TB.setMaximumHeight(self.RibbonMinimalHeight+self.FloatingTitleBarHeight)
                if TB.isFloating() is False:
                    TB.setMinimumHeight(self.RibbonMinimalHeight)
                    TB.setMaximumHeight(self.RibbonMinimalHeight)
        return

    def List_ReturnCustomToolbars(self):
        Toolbars = []

        List_Workbenches = Gui.listWorkbenches().keys()
        for WorkBenchName in List_Workbenches:
            if str(WorkBenchName) != "" or WorkBenchName is not None:                
                if str(WorkBenchName) != "NoneWorkbench":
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
                        Toolbars.append([Name, WorkBenchName])

        return Toolbars

    def List_ReturnCustomToolbars_Global(self):
        Toolbars = []
        CustomToolbars: list = App.ParamGet(
            "User parameter:BaseApp/Workbench/Global/Toolbar"
        ).GetGroups()

        for Group in CustomToolbars:
            Parameter = App.ParamGet(
                "User parameter:BaseApp/Workbench/Global/Toolbar/" + Group
            )
            Name = Parameter.GetString("Name")
            Toolbars.append([Name, "Global"])

        return Toolbars

    def List_AddCustomToolBarToWorkbench(self, workbenchName, CustomToolbar, Dict = None):
        ButtonList = []
        Commands = {}
        ShadowList = []
        
        if Dict is None:
            Dict = self.ribbonStructure["customToolbars"]
            
        # Get the commands from the custom panel
        if workbenchName in Dict:
            for toolbar in Dict[workbenchName]:
                if CustomToolbar.lower() == toolbar.lower():
                    Commands = Dict[workbenchName][toolbar]["commands"]

        # Create a QToolButton from the key and add it to the button list
        allButtons: list = []
        for key, value in list(Commands.items()):
            if key not in ShadowList:
                # Get the buttons with two ways, to be sure that all buttons are present
                #
                # 1. Get the buttons from the mainWindow. This way you will get dropdown like "electro magnetic boundarys from the FEM wob"
                # Get the toolbar from the mainwindow
                                
                # 3 If it is a macrobutton create a botton from it
                if key.startswith("Std_Macro"):
                    Button = self.CreateButtonFromCommand(key, False)
                    ButtonList.append(Button)
                
                try:
                    TB = mw.findChildren(QToolBar, value)
                    allButtons = TB[0].findChildren(QToolButton)
                    # remove empty buttons
                    for i in range(len(allButtons)):
                        if allButtons[i].text() == "":
                            allButtons.pop(i)
                except Exception:
                    pass
                # Find the matching button and add it the the button list
                for i in range(len(allButtons)):
                    button: QToolButton = allButtons[i]
                    if button.defaultAction().data() == key and key.startswith("Std_Macro") is False:
                        button.setObjectName(key)
                        ButtonList.append(button)
                        ShadowList.append(key)

                # 2. Get the command and create a button from it
                try:
                    # Get the command
                    Command = Gui.Command.get(key)
                    CommandName = key
                    if Command is None:
                        for CommandItem in self.List_Commands:
                            if CommandItem[2] == CommandName:
                                Command = Gui.Command.get(CommandItem[0])
                                # CommandName = (CommandItem[0])
                            if CommandItem[4] == CommandName:
                                Command = Gui.Command.get(CommandItem[0])
                                # CommandName = (CommandItem[0])
                    else:
                        Icon = Gui.getIcon(CommandInfoCorrections(CommandName)["pixmap"])
                        if Icon is not None and not Icon.isNull():                                                
                            Button = QToolButton()    
                            Button.setIcon(Icon)    
                            action = Command.getAction()                        
                            Button.addActions(action)
                            if type(action) is list and len(action) > 0:
                                Button.setDefaultAction(action[0])
                            if type(action) is QAction:
                                Button.setDefaultAction(action)
                        
                            Button.setText(CommandInfoCorrections(CommandName)["menuText"])
                            # Set the commandName as objectName as backup
                            Button.setObjectName(CommandName)
                            try:
                                if len(action) > 1:
                                    Icon = action[0].icon()
                                    menu = QMenu(self)
                                    menu.addActions(action)
                                    Button.setMenu(menu)
                            except Exception:
                                pass
                            # Add the button to the button list
                            ButtonList.append(Button)
                except:  # noqa: E722
                    e = traceback.format_exc()
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                    continue

        return ButtonList

    def CreateButtonFromCommand(self, CommandName: str, ActivateWorkBench = True):
        if CommandName.endswith("_ddb") is False and "Std_Macro" in CommandName:
            # Get the data from the parameters   
            preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")
            if CommandName in preferences.GetGroups():
                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{CommandName}")                            
                # Get the command info
                menuText = preferences.GetString("Menu")
                pixMap = preferences.GetString("Pixmap")
                macro = preferences.GetString("Script")
                shortcut = preferences.GetString("Accel")
                tooltipUser = preferences.GetString("Tooltip")
                tooltip = ""
                if tooltipUser != "":
                    tooltip = f"<b>{menuText}</b> (<i>{shortcut}</i>)<br></br>{tooltipUser}<br></br><i>{macro}</i>"
                    if shortcut != "":
                        tooltip = f"<b>{menuText}</b><br></br>{tooltipUser}<br></br><i>{macro}</i>"
                if tooltipUser == "": 
                    tooltip = f"<b>{menuText}</b><br></br><i>{macro}</i>"
                    if shortcut != "":
                        tooltip = f"<b>{menuText}</b> <i>{shortcut}</i>)<br></br>(<i>{macro}</i>"
                
                action = QAction()
                action.setData(CommandName)
                action.setText(menuText)
                action.setObjectName(CommandName)
                action.setToolTip(tooltip)
                action.triggered.connect(lambda: self.RunCommand(action.objectName()))
                
                # Create a button
                Button = QToolButton()
                Button.setText(menuText)  
                Button.setToolTip(tooltip)
                # Set the commandName as objectName as backup
                Button.setObjectName(CommandName)
                # Add the action to the button
                Button.addAction(action)
                Button.setDefaultAction(action)

                # Set the icon
                Icon = self.ReturnCommandIcon(pixMap)
                if Icon is None or (Icon is not None and Icon.isNull()):
                    Icon = QIcon()
                    Icon.addPixmap(QPixmap(preferences.GetString("Pixmap")))
                if Icon is not None and Icon.isNull() is False:
                    action.setIcon(Icon)
                    Button.setIcon(Icon)
                return Button
                
        if CommandName.endswith("_ddb") is False and "Std_Macro" not in CommandName:
            try:            
                # Activate the workbench, the command belongs to. Otherwise, the command wont be created later
                # Get the current category
                currentCategory = self.currentCategory()
                if ActivateWorkBench is True:
                    for CommandItem in self.List_Commands:
                        if CommandItem[0] == CommandName:
                            if (CommandItem[3] != "General" and CommandItem[3] != "Global" and CommandItem[3] != "Standard" and CommandItem[3] != "" and CommandItem[3 != "Macro"]):                                
                                if CommandItem[3] not in self.isWbLoaded:
                                    # Activate the workbench if not loaded
                                    self.isWbLoaded[CommandItem[3]] = Gui.activateWorkbench(CommandItem[3])
                                if CommandItem[3] in self.isWbLoaded and self.isWbLoaded[CommandItem[3]] is False:    
                                    # Activate the workbench if not loaded
                                    self.isWbLoaded[CommandItem[3]] = Gui.activateWorkbench(CommandItem[3])
                                    break
                # Set the current  category after activating the workbench
                self.setCurrentCategory(currentCategory)
                Gui.activateWorkbench(currentCategory.objectName())
                
                # Enable all buttons, so you can access them with a right click
                self.actionList = []
    
                # Get the command
                Command = Gui.Command.get(CommandName)
                action = None            
                Icon = QIcon()
                if Command is not None:                    
                    FreeCAD_Icons = os.path.abspath(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons"))
                    for root, dirs, files in os.walk(FreeCAD_Icons):
                        for fileName in files:
                            if CommandName in fileName:
                                Icon.addPixmap(QPixmap(os.path.join(root, fileName)))
                    if Icon is not None and Icon.isNull():
                        Icon = Gui.getIcon(
                            CommandInfoCorrections(CommandName)[
                                "pixmap"
                            ]
                        )
                    if Icon is not None and Icon.isNull():
                        Icon = self.ReturnCommandIcon(CommandName)
                        
                    action = Command.getAction()
                    Button = QToolButton()                                
                    try:
                        if len(action) > 1:
                            Icon = action[0].icon()  
                    except Exception:
                        pass

                    if type(action) is list and len(action) > 1:
                        # Button.addActions(action)
                        Button.setDefaultAction(action[0])
                        menu = QMenu()
                        menu.addActions(action)
                        Button.setMenu(menu)
                        # For some reason, the line below, activates the menus.
                        # Otherwise the button wont be an dropdown button.
                        Button.menu()
                    if type(action) is QAction or (type(action) is list and len(action) == 1):
                        if isinstance(action, list):
                            Button.addAction(action[0])
                            Button.setDefaultAction(action[0])
                        if isinstance(action, QAction):
                            Button.addAction(action)
                            Button.setDefaultAction(action)
                    # if there is no action or an empty action, create a new one
                    if action is None or (type(action) is list and len(action) == 0):
                        # Create the action and use the runCommand from FC
                        action = QAction(mw)
                        action.setText(CommandInfoCorrections(CommandName)["menuText"])
                        action.setObjectName(CommandName)
                        action.triggered.connect(lambda: self.RunCommand(action.objectName()))
                        # Add the action to the button
                        Button.addAction(action)
                        Button.setDefaultAction(action)
                    if action is None:
                        StandardFunctions.Print(f"Ribbon UI: {CommandName} has no action!")
                            
                    if Icon is not None and Icon.isNull():
                        Button.setIcon(Icon)
                    Button.setText(CommandInfoCorrections(CommandName)["menuText"])
                    if Button.text() == "":
                        Button.setText(CommandName)
                    Button.setToolTip(CommandName)
                    # Set the commandName as objectName as backup
                    Button.setObjectName(CommandName)
                    
                    return Button

                # If the command is None, it is probally a command from a FreeCAD dropdow button.
                # Try to get its QAction and create a button from it.
                # The commands needs to have either the name or title of its workbench in it
                if Command is None:
                    # Get the workbence
                    WorkBenchName = ""
                    for item in Gui.listWorkbenches().keys():
                        if CommandName.split("_")[0] in item:
                            WorkBenchName = item
                    
                    # If you have a workbench name, continue
                    if WorkBenchName != "":
                        # get the workbench
                        wb = Gui.getWorkbench(WorkBenchName)

                        # If you heve the workbench, continue
                        if wb is not None:
                            # Get the toolbars with their commands from the workbench
                            dictCommands: dict = wb.getToolbarItems()
                            # Go through the toolbar commands              
                            for Toolbar, ToolbarCommands in dictCommands.items():
                                for ToolbarCommand in ToolbarCommands:
                                    # Get the actual command
                                    command = Gui.Command.get(ToolbarCommand)
                                    if command is not None:
                                        # If the command has more actions, it is a dropdown button
                                        if len(command.getAction()) > 1:
                                            # Go through its child buttons and get the action
                                            for i in range(len(command.getAction()) - 1):
                                                action = command.getAction()[i]
                                                # If the action is not empty, and the objectname maches the commandName
                                                # Create a button with this action and return it
                                                if action is not None and (action.icon() is not None and not action.icon().isNull()):
                                                    if action.objectName() == CommandName:
                                                        Button = QToolButton()
                                                        if isinstance(action, list):
                                                            Button.addAction(action[0])
                                                            Button.setDefaultAction(action[0])
                                                        if isinstance(action, QAction):
                                                            Button.addAction(action)
                                                            Button.setDefaultAction(action)

                                                        return Button
                    
            except:  # noqa: E722
                e = traceback.format_exc()
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                return None
        
        if CommandName.endswith("_ddb"):
            try:
                # Get the actions and add them one by one
                Button = QToolButton()
                Dict = self.ribbonStructure
                if self.CustomizeEnabled:
                    Dict = self.workBenchDict
                QuickAction = self.returnCustomDropDown(CommandName, Dict=Dict)                
                menu = QMenu()
                for action in QuickAction:
                    if type(action) is list and len(action) > 0:
                        menu.addAction(action[0])
                    if type(action) is QAction:
                        menu.addAction(action)
                Button.setMenu(menu)
                # # Set the default action
                Button.setDefaultAction(QuickAction[0])                                
                # # Store the commmandName as a property
                # button.setProperty("CommandName", command)
                # Set the commandName as objectName as backup
                Button.setObjectName(CommandName)
                Button.setToolTip(CommandName)
                return Button
            except:  # noqa: E722
                e = traceback.format_exc()
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                return None
        return None

    def LoadDropDownAction(self, CommandName):
        try:
            # If the commandname can be split into a name and number, it is part of a FreeCAD dropdown
            if len(CommandName.split(", ")) > 1 and CommandName.split(", ")[1].isdigit():
                # Split the commandname
                CommandName_1 = CommandName.split(", ")[0]
                ActionNumber = int(CommandName.split(", ")[1])
                # Get the parent command
                ParentCommand = Gui.Command.get(CommandName_1)
                # If parent is not none, get the action based on the number
                if ParentCommand is not None:
                    action = ParentCommand.getAction()[ActionNumber]
                    # Set the commandname as data
                    action.setData(CommandName)
                    # return as a list
                    return [action]
            else:
                action = Gui.Command.get(CommandName).getAction()
                if isinstance(action, list):
                    return action
                if isinstance(action, QAction):
                    return [action]
        except:  # noqa: E722
            e = traceback.format_exc()
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
            pass

    def LoadMarcoFreeCAD(self, scriptName):
        if self.MainWindowLoaded is True:
            script = os.path.join(pathScripts, scriptName)
            if script.endswith(".py"):
                App.loadFile(script)
        return

    def ReturnRibbonHeight(self, offset=0):
        # Get the name of the current workbench
        workbenchName = self.currentCategory().objectName()
        
        # Set the ribbon height.
        ribbonHeight = 0
        
        # If text is enabled for large button, the height is modified.
        LargeButtonHeight = Parameters.ICON_SIZE_LARGE
        
        # Check whichs is has the most height: 3 small buttons, 2 medium buttons or 1 large button
        # and set the height accordingly
        #
        if self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] == 3:
            if (
                Parameters.ICON_SIZE_SMALL * 3
                >= Parameters.ICON_SIZE_MEDIUM * 2
                and Parameters.ICON_SIZE_SMALL * 3 >= LargeButtonHeight
            ):
                ribbonHeight = Parameters.ICON_SIZE_SMALL * 3 + self.ButtonSpacing*2
            if (
                Parameters.ICON_SIZE_MEDIUM * 2
                > Parameters.ICON_SIZE_SMALL * 3
                and Parameters.ICON_SIZE_MEDIUM * 2 > LargeButtonHeight
            ):
                ribbonHeight = Parameters.ICON_SIZE_MEDIUM * 2 + self.ButtonSpacing
            if (
                Parameters.ICON_SIZE_LARGE > Parameters.ICON_SIZE_SMALL * 3
                and Parameters.ICON_SIZE_LARGE > Parameters.ICON_SIZE_MEDIUM * 2
            ):
                ribbonHeight = LargeButtonHeight
        
        # If there only medium or small buttons
        if self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"]  == 2 and self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"] == 0 and self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] < 3:
            if Parameters.ICON_SIZE_SMALL * 2 < Parameters.ICON_SIZE_MEDIUM or self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] < 2:
                ribbonHeight = Parameters.ICON_SIZE_MEDIUM * 2 + self.ButtonSpacing
            if Parameters.ICON_SIZE_SMALL * 2 > Parameters.ICON_SIZE_MEDIUM and self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] == 2:
                ribbonHeight = Parameters.ICON_SIZE_SMALL * 2 + self.ButtonSpacing
        
        # If there only medium or large buttons
        if self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"]  <= 2 and self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"] == 1 and self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] < 3:
            if self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"] < 2:
                ribbonHeight = LargeButtonHeight
            if self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"] == 2:
                if Parameters.ICON_SIZE_MEDIUM * 2 > LargeButtonHeight:
                    ribbonHeight = Parameters.ICON_SIZE_MEDIUM * 2 + self.ButtonSpacing
                if Parameters.ICON_SIZE_MEDIUM * 2 <= LargeButtonHeight:
                    ribbonHeight = LargeButtonHeight
        
        result = ribbonHeight + offset
        if Parameters.HIDE_PANEL_TITLES is True:
            ribbonHeight + offset - self.panelTitleheight
        return result

    def ReturnCommandIcon(self, CommandName: str, pixmap: str = "") -> QIcon:
        """_summary_

        Args:
            CommandName (str): Name of the command
            pixmap (str, optional): Add a pixmap as backup. Defaults to "".

        Returns:
            QIcon: the command icon.
        """
        # Get the standard pixmap, if a pixmap is not provided
        if pixmap == "":
            pixmap = StandardFunctions.CommandInfoCorrections(CommandName)["pixmap"]
        # Define an empty icon
        Icon = QIcon()
        # Try to get the icon from file
        if Icon is None or (Icon is not None and Icon.isNull()):
            FreeCAD_Icons = os.path.abspath(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons"))
            for root, dirs, files in os.walk(FreeCAD_Icons):
                for fileName in files:
                    if CommandName in fileName:
                        Icon = QIcon()
                        Icon.addPixmap(QPixmap(os.path.join(root, fileName)))

                    if (str(CommandName).endswith("_ddb") and "dropdownButtons" in self.ribbonStructure):
                        for (DropDownCommand,Commands) in self.ribbonStructure["dropdownButtons"].items():
                            for CommandItem in self.List_Commands:
                                if Commands[0][0] == CommandItem[0]:
                                    pixmap = StandardFunctions.CommandInfoCorrections(CommandItem[0])["pixmap"]
                                    Icon = StandardFunctions.returnQiCons_Commands(CommandItem[0], pixmap)

        # If the icon is still empty, try to get it from FreeCAD. This will only work with loaded workbenches.
        # Therefore this is the last resort
        if Icon is None or (Icon is not None and Icon.isNull()):
            Icon = StandardFunctions.returnQiCons_Commands(CommandName, pixmap)
            if (str(CommandName).endswith("_ddb") and "dropdownButtons" in self.ribbonStructure):
                    for (DropDownCommand,Commands) in self.ribbonStructure["dropdownButtons"].items():
                        for CommandItem in self.List_Commands:
                            if Commands[0][0] == CommandItem[0]:
                                pixmap = StandardFunctions.CommandInfoCorrections(CommandItem[0])["pixmap"]
                                Icon = StandardFunctions.returnQiCons_Commands(CommandItem[0], pixmap)

        if Icon is None or (Icon is not None and Icon.isNull()):
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: An icon retrieved from data file for '{CommandName}'")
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
                            Icon: QIcon = (Serialize_Ribbon.deserializeIcon(IconItem[1]))
                            # Add the icons to open the dialog faster a second time
                            item = [IconItem[0], Icon]
                            
                            return Icon
                except:
                    e = traceback.format_exc()
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI: Trying the get an icon for {CommandName}\n{e}", 'Warning')
                    pass
        if Icon is None or (Icon is not None and Icon.isNull()):
            return None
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
                if type(item[1]) == str:
                    Pixmap = QPixmap(item[1])
                    icon = QIcon(Pixmap)
                else:
                    icon = item[1]
                return icon
        if icon is None or (icon is not None and icon.isNull()):
            workbench = Gui.getWorkbench(WorkBenchName)
            if type(workbench.Icon) == str:
                Pixmap = QPixmap(workbench.Icon)
                icon = QIcon(Pixmap)
            else:
                icon = QIcon(workbench.Icon)
            return icon
        if icon is None or (icon is not None and icon.isNull()):
            if pixmap != "":
                icon = Gui.getIcon(pixmap)
                return icon
        return icon

    def RunCommand(self, Command: str):
        try:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI: {Command} has no action and was run from console!")
            Gui.runCommand(Command)
        except Exception:
            pass
        return

    def returnCustomDropDown(self, CommandName, Dict = ribbonStructure):
        actionList = []

        try:
            for DropDownCommand, Commands in Dict["dropdownButtons"].items():
                if CommandName == DropDownCommand:
                    for CommandItem in Commands:
                        if CommandItem[0].startswith("Std_Macro") is False:
                            Command = Gui.Command.get(CommandItem[0])
                            if Command is not None:
                                action = Command.getAction()
                                if action is not None:
                                    actionList.append(action)
                        if CommandItem[0].startswith("Std_Macro"):
                            button = self.CreateButtonFromCommand(CommandItem[0])
                            action = button.defaultAction()
                            if action is not None:
                                actionList.append(action)
                        
            return actionList
        except:  # noqa: E722
            e = traceback.format_exc()
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
            return []

    def CheckLanguage(self):
        FreeCAD_preferences = App.ParamGet("User parameter:BaseApp/Preferences/General")
        if "language" in self.ribbonStructure:
            if self.ribbonStructure["language"] != FreeCAD_preferences.GetString(
                "Language") and FreeCAD_preferences.GetString(
                "Language") != "":
                if "workbenches" in self.ribbonStructure:
                    for workbenchName in self.ribbonStructure["workbenches"]:
                        if "toolbars" in self.ribbonStructure["workbenches"][workbenchName]:
                            for ToolBar in self.ribbonStructure["workbenches"][workbenchName]["toolbars"]:
                                if ("commands" in self.ribbonStructure["workbenches"][workbenchName]["toolbars"][ToolBar]):
                                    for Command in self.ribbonStructure["workbenches"][workbenchName]["toolbars"][ToolBar]["commands"]:
                                        self.ribbonStructure["workbenches"][workbenchName]["toolbars"][ToolBar]["commands"][Command]["text"] = ""
                                        StandardFunctions.Print("Ribbon UI: Custom text are reset because the language was changed")
        return
    
    def WriteButtonSettings(self, ButtonWidget, panel, property: dict = {"size": "small",}):
        # Get tabBar
        parent = panel.parent()
        count = 0
        while (count < 10):
            if type(parent) == RibbonNormalCategory or type(parent) == RibbonContextCategory:
                break
            else:
                parent = parent.parent()
        # Get the workbench name                    
        WorkBenchName = parent.objectName()

        # Get the current data from the ribbonstructure
        CommandName = ""
        if type(ButtonWidget.parent()) is CustomControls:
            CommandName = ButtonWidget.parent().objectName()
        else:
            for child in ButtonWidget.children():
                if (
                    type(child) == QToolButton
                    and child.objectName() == "CommandButton"
                ):
                    CommandName = child.defaultAction().data()
                    if CommandName == "" or CommandName is None:
                        if isinstance(child.actions(), list):
                            CommandName = child.actions()[0].objectName()
                        if isinstance(child.actions(), QAction):
                            CommandName = child.actions().data()

        if CommandName != "" and CommandName is not None:        
            for key, value in property.items():
                StandardFunctions.add_keys_nested_dict(
                    self.workBenchDict,
                    [
                        "workbenches",
                        WorkBenchName,
                        "toolbars",
                        panel.objectName(),
                        "commands",
                        CommandName,
                        key,
                    ],
                    endEmpty=True
                )
                self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["commands"][CommandName][key] = value       
        return
                      
    def ReturnPanelTitle(self, panel: RibbonPanel, dict: dict = {}, filterOnly = False):
        if bool(dict) is False:
            dict = self.ribbonStructure
        workbenchName = self.currentCategory().objectName()
        panelName = panel.objectName()
        # Get the workbenchTitle
        index = None
        for i in range(len(self.tabBar().tabTitles())):
            name = self.tabBar().tabData(i)
            if name == workbenchName:
                index = i
                break
        workbenchTitle = self.tabBar().tabText(index)
        title = StandardFunctions.TranslationsMapping(workbenchName, panelName)
        
        if filterOnly is False:
            if "workbenches" in dict:
                if workbenchName in dict["workbenches"]:
                    if "toolbars" in dict["workbenches"][workbenchName]:
                        if panelName in dict["workbenches"][workbenchName]["toolbars"]:
                            if "title" in dict["workbenches"][workbenchName]["toolbars"][panelName]:
                                if dict["workbenches"][workbenchName]["toolbars"][panelName]["title"] != "":
                                    return dict["workbenches"][workbenchName]["toolbars"][panelName]["title"]
        # Change the name of the view panels to "View"
        if (
            title.lower() == str("Views - Ribbon_newPanel").lower()
            or title.lower() == str("Individual views").lower()
        ):
            return " Views "
        else:
            # Remove possible workbench names from the titles
            if (
                "_custom" not in title
                and "_global" not in title
                and "_newPanel" not in title
            ):
                List = [
                    workbenchName,
                    workbenchTitle,
                    workbenchTitle.replace(" ", ""),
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
        
        # remove spaces from start and end
        title = title.lstrip().rstrip()
        return title
    
    def CreatePanel(self, 
                    workbenchName: str, 
                    panelName: str, 
                    addPanel = True, 
                    Dict: dict = {}, 
                    UpdateDict = False, 
                    ignoreColumnLimit = False, 
                    showEnableControl = False, 
                    enableSeparator = False, 
                    ExtraCommand = "",
                    ActivateButtons = False,
                    ActivateWorkbench = True,
                    Category = None,
                    CheckCustomPanels = True
                    ):

        if bool(Dict) is False:
            Dict = self.ribbonStructure
        
        if Category is None:
            Category = self.currentCategory()

        # If the panel is replaced by a custom panel, just return
        if CheckCustomPanels is True and "customToolbars" in Dict and workbenchName in Dict["customToolbars"]:
            for CustomPanel in Dict["customToolbars"][workbenchName]:
                if "commands" in Dict["customToolbars"][workbenchName][CustomPanel]:
                    for command in Dict["customToolbars"][workbenchName][CustomPanel]["commands"]:
                        if Dict["customToolbars"][workbenchName][CustomPanel]["commands"][command] == panelName:                        
                            return
                    
        # Make sure that a old newPanel is not added
        if "newPanels" in Dict and "_newPanel" in panelName:
            if "Global" in Dict["newPanels"] and panelName not in Dict["newPanels"]["Global"]:
                if workbenchName in Dict["newPanels"] and panelName not in Dict["newPanels"][workbenchName]:
                    return
                
        if UpdateDict is True:
            Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["workbenches", workbenchName, "toolbars"], endEmpty=True)
               
        # Create the panel, use the toolbar name as title
        title = StandardFunctions.TranslationsMapping(workbenchName, panelName)
        panel = RibbonPanel(title=title, showPanelOptionButton=True)
        if addPanel is True:
            # Check if a panel with the same name is already present
            IsPresent = False
            for currentTitle, currentPanel in Category.panels().items():
                if currentTitle == title:
                    IsPresent = True
                    break
            # if not, just add it
            if IsPresent is False:
                panel: RibbonPanel = Category.addPanel(
                    title=title,
                    showPanelOptionButton=True,
                )
                # Update the dict of the currentCategory with the new panel
                Category._panels[title] = panel
            # If so delete the current one and add the new one
            if IsPresent:
                Category.removePanel(title)
                panel: RibbonPanel = Category.addPanel(
                    title=title,
                    showPanelOptionButton=True,
                )
                # Update the dict of the currentCategory with the new panel
                Category._panels[title] = panel
                
        panel.setObjectName(panelName)
        panel.panelOptionButton().hide()
        panel.setAcceptDrops(True)
        
        # Add a drag function to the panel
        def mouseMoveEvent(self, e, customizeEnabled: bool):
            if e.buttons() == Qt.MouseButton.LeftButton and customizeEnabled is True:
                try:
                    drag = QDrag(self)
                    mime = QMimeData()
                    drag.setMimeData(mime)
                    pixmap = QPixmap(self.size())
                    self.render(pixmap)
                    drag.setPixmap(pixmap)
                    try:

                        drag.exec(Qt.DropAction.MoveAction)
                    except Exception:
                        drag.exec_(Qt.MoveAction)
                except:  # noqa: E722
                    e = traceback.format_exc()
                    if Parameters.DEBUG_MODE is True:
                        StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
        
        panel.mouseMoveEvent = lambda e: mouseMoveEvent(panel, e, self.CustomizeEnabled)

        # get list of all buttons in toolbar
        allButtons: list = []
        if panelName.endswith("_newPanel") is False and panelName.endswith("_custom") is False:
            try:
                TB = mw.findChildren(QToolBar, panelName)
                allButtons = TB[0].findChildren(QToolButton)
                # remove empty buttons
                for i in range(len(allButtons)):
                    button: QToolButton = allButtons[i]
                    try:
                        if button.defaultAction() is None:
                            if isinstance(button.actions(), list):
                                button.setDefaultAction(button.actions()[0])
                            if isinstance(button.actions(), QAction):
                                button.setDefaultAction(button.actions())
                        button.setObjectName(button.defaultAction().data())
                    except Exception:
                        pass
            except Exception:
                pass
            
        # If it is a custom dropdown that is present on the panel, create a button for it.
        if workbenchName in Dict["workbenches"]:  # noqa: SIM102
            if (
                panelName != ""
                and "toolbars" in Dict["workbenches"][workbenchName]
                and panelName in Dict["workbenches"][workbenchName]["toolbars"]
                and "commands" in Dict["workbenches"][workbenchName]["toolbars"][panelName]
            ):
                # Add custom dropdown buttons to the list that are on default panels
                for command in Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"]:
                    if command is not None and command !="":
                        if command.endswith("_ddb"):
                            for DropdownCommand, Commands in Dict["dropdownButtons"].items():
                                if DropdownCommand == command:
                                    button = QToolButton()
                                    menu = QMenu()

                                    currentCategory = Category
                                    for CommandItem in self.List_Commands:
                                        if CommandItem[0] == Commands[1][0] and ActivateWorkbench is True:
                                            if (CommandItem[3] != "General" and CommandItem[3] != "Global" and CommandItem[3] != "Standard"):                                
                                                if CommandItem[3] not in self.isWbLoaded:
                                                    # Activate the workbench if not loaded
                                                    self.isWbLoaded[CommandItem[3]] = Gui.activateWorkbench(CommandItem[3])
                                                if CommandItem[3] in self.isWbLoaded and self.isWbLoaded[CommandItem[3]] is False:    
                                                    # Activate the workbench if not loaded
                                                    self.isWbLoaded[CommandItem[3]] = Gui.activateWorkbench(CommandItem[3])
                                                    break
                                                                                                    
                                                # Set the current  category after activating the workbench
                                                self.setCurrentCategory(currentCategory)
                                                if ActivateWorkbench is True:
                                                    Gui.activateWorkbench(currentCategory.objectName())

                                    # Get the actions and add them one by one
                                    for CommandItem in Commands:
                                        Command = ""
                                        action = None
                                        if CommandItem[0].startswith("Std_Macro") is False:
                                            Command = Gui.Command.get(CommandItem[0])
                                            if Command is not None:
                                                action = Command.getAction()  
                                        if CommandItem[0].startswith("Std_Macro") is True:
                                            Command  = self.CreateButtonFromCommand(CommandItem[0], False)
                                            action = Command.actions()
                                        # Get the command. If success, get the actions
                                        if action is not None: 
                                            # if it just one command, just add it to the menu                                                                         
                                            if len(action) == 1:
                                                menu.addAction(action[0])     
                                            # If there are more commands, create a submenu 
                                            # ToDo: (make a seperate function for nested menus)                                   
                                            if len(action) > 1:  
                                                subMenu = QMenu()
                                                subMenu.addActions(action)                                           
                                                subMenu.setTitle(StandardFunctions.CommandInfoCorrections(CommandItem[0])["menuText"])
                                                subMenu.setIcon(self.ReturnCommandIcon(CommandItem[0]))
                                                menu.addMenu(subMenu)
                                    # If the menu is not empty, add it to the button, set the button properties 
                                    # and add the button to the button list
                                    if len(menu.actions()) > 0:                                          
                                        button.setMenu(menu)
                                        # # Set the default action
                                        button.setDefaultAction(menu.actions()[0])                                
                                        # # Store the commmandName as a property
                                        # button.setProperty("CommandName", command)
                                        # Set the commandName as objectName as backup
                                        button.setObjectName(DropdownCommand)
                                        button.setToolTip(DropdownCommand)
                                        # Add the button
                                        allButtons.append(button)
                                        # For some reasen this is needed, otherwise the wrong button is shown
                                        f"{button.objectName()}, {button.menu()}"
                       
        # Add custom panels
        if panelName.endswith("_custom"):
            customList = self.List_AddCustomToolBarToWorkbench(workbenchName, panelName, Dict = Dict["customToolbars"])
            allButtons.extend(customList)
        
        # Add newPanels
        if panelName.endswith("_newPanel"):
            if (
                workbenchName in Dict["workbenches"]
                and "toolbars" in Dict["workbenches"][workbenchName]
                and panelName in Dict["workbenches"][workbenchName]["toolbars"]
                and "commands" in Dict["workbenches"][workbenchName]["toolbars"][panelName]
                ):                    
                    Commands = Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"]
                    for CommandName in Commands:
                        # Create a button
                        button = self.CreateButtonFromCommand(CommandName, ActivateWorkBench=ActivateWorkbench)
                        if button is not None:
                            button.setObjectName(CommandName)
                            if button not in allButtons:
                                allButtons.append(button)
        
        # Add global newPanels
        if panelName.endswith("_newPanel"):
            if "Global" in Dict["newPanels"]:
                if panelName in Dict["newPanels"]["Global"]:
                    Commands = Dict["newPanels"]["Global"][panelName]
                    for CommandItem in Commands:
                        CommandName = CommandItem[0]
                        # Create a button
                        button = self.CreateButtonFromCommand(CommandName, ActivateWorkBench=ActivateWorkbench)
                        if button is not None:
                            button.setObjectName(CommandName)  
                            if button not in allButtons:                                  
                                allButtons.append(button)
                
        # add the extra commands to the command list that are present in the dict and not part of a newPanel.
        # (For a global newPanel, all commands are extra and are already added)
        testList = []
        if workbenchName in Dict["workbenches"]:
            if (
                panelName != ""
                # and not panelName.endswith("_newPanel")
                and "toolbars" in Dict["workbenches"][workbenchName]
                and panelName in Dict["workbenches"][workbenchName]["toolbars"]
            ):
                for orderedToolbar in Dict["workbenches"][workbenchName]["toolbars"]:
                    if orderedToolbar.lower() == panelName.lower():
                        if "commands" in Dict["workbenches"][workbenchName]["toolbars"][panelName]:
                            for Command in Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"]:
                                if Command != "order":
                                    if "IsExtra" in Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][Command]:
                                        # testList.append(Command)
                                        # Check if it is not part of a custom panel
                                        if "customToolbars" in Dict and workbenchName in Dict["customToolbars"] and panelName in Dict["customToolbars"][workbenchName]:
                                            Commands = Dict["customToolbars"][workbenchName][panelName]["commands"]
                                            for customCommand in Commands:
                                                if customCommand == Command:
                                                    continue

                                        ExtraCommand = self.CreateButtonFromCommand(Command, ActivateWorkBench=ActivateWorkbench)
                                        if ExtraCommand is not None:                                                
                                            ExtraCommand.setObjectName(Command)
                                            allButtons.append(ExtraCommand)
                                            
                                            if Command.startswith("Std_Macro"):
                                                preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/{Command}")                            
                                                # Get the command info
                                                menuText = preferences.GetString("Menu")
                                                pixMap = preferences.GetString("Pixmap")
                                                Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][Command]["text"] = menuText
                                                Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][Command]["icon"] = pixMap

        # add separators to the command list.
        if workbenchName in Dict["workbenches"]:
            if (
                panelName != ""
                and "toolbars" in Dict["workbenches"][workbenchName]
                and panelName in Dict["workbenches"][workbenchName]["toolbars"]
            ):
                for orderedToolbar in Dict["workbenches"][workbenchName]["toolbars"]:
                    if orderedToolbar.lower() == panelName.lower():
                        if ("order" in Dict["workbenches"][workbenchName]["toolbars"][panelName]) and type(Dict["workbenches"][workbenchName]["toolbars"][panelName]["order"]) is list:
                            for j in range(len(Dict["workbenches"][workbenchName]["toolbars"][panelName]["order"])):
                                try:
                                    if ("separator" in Dict["workbenches"][workbenchName]["toolbars"][panelName]["order"][j].lower()):
                                        separator = QToolButton()
                                        separator.setText(Dict["workbenches"][workbenchName]["toolbars"][panelName]["order"][j])
                                        separator.setObjectName(separator.text())
                                        allButtons.insert(j, separator)
                                except Exception:
                                    pass
        
        if workbenchName in Dict["workbenches"]:
            # order buttons like defined in ribbonStructure
            if (
                "toolbars" in Dict["workbenches"][workbenchName]
                and panelName in Dict["workbenches"][workbenchName]["toolbars"]
                and "order" in Dict["workbenches"][workbenchName]["toolbars"][panelName]
            ):
                OrderList: list = Dict["workbenches"][workbenchName]["toolbars"][panelName]["order"]
                
                # XXX check that positionsList consists of strings only
                def sortButtons(button: QToolButton):
                    # Use the text from the button
                    Text = button.objectName()
                    # Define a position variable
                    position = None
                    # Try to get the position, if it fails, put it at the end
                    try:
                        position = OrderList.index(Text)
                    except ValueError:
                        position = 999999

                    return position

                allButtons.sort(key=sortButtons)

        # add buttons to panel
        shadowList = [] # if buttons are used in multiple workbenches, they can show up double. (Sketcher_NewSketch)
        # for button in allButtons:
        # needed to count the number of small buttons in a column. (bug fix with adding separators)
        NoSmallButtons_spacer = 0
        # needed to count the number of medium buttons in a column. (bug fix with adding separators)
        NoMediumButtons_spacer = 0

        # Define the rowCount and column count
        columnCount = 0
        smallButtons = []
        mediumButtons = []
        largeButtons = []
        # Set the maximum columns
        maxColumns = Parameters.MAX_COLUMN_PANELS

        # Define an action list of the actions that are byond the maximum columns
        ButtonList = []

        # Go through the button list:
        newOrderList = []
        for i in range(len(allButtons)):
            button = allButtons[i]
            CommandName = button.objectName()
            
            # count the number of buttons per type. Needed for proper sorting the buttons later.
            buttonSize = self.DefaultButtonStyle
            try:
                buttonSize = Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["size"]
                # If a layout is set with a different default size, adjust the button size
                if buttonSize == "small" and buttonSize != self.DefaultButtonStyle:
                    buttonSize = self.DefaultButtonStyle
                if buttonSize == "":
                    buttonSize = self.DefaultButtonStyle
                
                if buttonSize == "small":
                    NoSmallButtons_spacer += 1
                if buttonSize == "medium":
                    NoMediumButtons_spacer += 1
            except Exception:
                pass
            
            # Panel overflow behaviour ----------------------------------------------------------------
            #
            # get the number of rows in the panel and store the maximum number of rows per wb.
            if workbenchName not in self.MaxRowsPerWB:
                Standard_Functions_Ribbon.add_keys_nested_dict(self.MaxRowsPerWB, [workbenchName, "SmallButtons", "Rows"])
                Standard_Functions_Ribbon.add_keys_nested_dict(self.MaxRowsPerWB, [workbenchName, "MediumButtons", "Rows"])
                Standard_Functions_Ribbon.add_keys_nested_dict(self.MaxRowsPerWB, [workbenchName, "LargeButtons", "Rows"])
                Standard_Functions_Ribbon.add_keys_nested_dict(self.MaxRowsPerWB, [workbenchName, "SmallButtonsPresent"])
                Standard_Functions_Ribbon.add_keys_nested_dict(self.MaxRowsPerWB, [workbenchName, "MediumButtonsPresent"])
                Standard_Functions_Ribbon.add_keys_nested_dict(self.MaxRowsPerWB, [workbenchName, "LargeButtonsPresent"])
                self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] = 0
                self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"] = 0
                self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"] = 0
                self.MaxRowsPerWB[workbenchName]["SmallButtonsPresent"] = False
                self.MaxRowsPerWB[workbenchName]["MediumButtonsPresent"] = False
                self.MaxRowsPerWB[workbenchName]["LargeButtonsPresent"] = False
            if buttonSize == "small":
                smallButtons.append(button)
                mediumButtons.clear()
                largeButtons.clear()
                if len(smallButtons) == 3:
                    columnCount = columnCount + 1
                    smallButtons.clear()
                    # Store the number of rows for this workbench
                    self.MaxRowsPerWB[workbenchName]["SmallButtons"]["Rows"] = 3
                    # Save that small buttons are present
                    self.MaxRowsPerWB[workbenchName]["SmallButtonsPresent"] = True
            if buttonSize == "medium":                
                smallButtons.clear()
                mediumButtons.append(button)
                largeButtons.clear()
                if len(mediumButtons) == 2:
                    columnCount = columnCount + 1
                    mediumButtons.clear()
                    # Store the number of rows for this workbench
                    self.MaxRowsPerWB[workbenchName]["MediumButtons"]["Rows"]  = 2
                    # Save that medium buttons are present
                    self.MaxRowsPerWB[workbenchName]["MediumButtonsPresent"] = True
            if buttonSize == "large":                
                smallButtons.clear()
                mediumButtons.clear()
                largeButtons.append(button)
                if len(largeButtons) == 1:
                    columnCount = columnCount + 1
                    largeButtons.clear()
                    # Store the number of rows for this workbench
                    self.MaxRowsPerWB[workbenchName]["LargeButtons"]["Rows"]  = 1
                    # Save that large buttons are present
                    self.MaxRowsPerWB[workbenchName]["LargeButtonsPresent"] = True

            # if the button has not text, remove it, skip it and increase the counter.
            if button.text() == "":                  
                continue
            # If the command is already there, remove it, skip it and increase the counter.
            elif CommandName in shadowList:                             
                continue
            else:
                # If the number of columns is more than allowed,
                # Add the actions to the OptionPanel instead.
                if maxColumns > 0 and ignoreColumnLimit is False:                   
                    # if the last item before the optionpanel is an separator, skip it
                    if columnCount > maxColumns and "separator" in button.text():
                        continue
                    if columnCount > maxColumns and "separator" not in button.text():
                        if (
                            (buttonSize == "small" and len(smallButtons) == 0) or 
                            (buttonSize == "medium" and len(mediumButtons) == 0) or 
                            (buttonSize == "large" and len(largeButtons) == 0)
                        ):
                            ButtonList.append(button)
                            panel.panelOptionButton().show()
                        continue

                # If the last item is not an separator, you can add an separator
                # With an paneloptionbutton, use an offset of 2 instead of 1 for i.
                if "separator" in button.text() and i < len(allButtons):
                    prevButton = allButtons[i-1]
                    if "separator" in prevButton.text():
                        continue
                    
                    separatorWidget = CustomWidgets.CustomSeparator()
                    rowSpan = 6
                    separator = panel.addWidget(separatorWidget, rowSpan=rowSpan, fixedHeight=False, alignment=Qt.AlignmentFlag.AlignTop)
                    separator.setObjectName(button.text())
                    separator.setDisabled(not enableSeparator)
                    separator.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.MinimumExpanding)
                    if enableSeparator is True:
                        separator.setFixedWidth(16)
                    separator.setStyleSheet(
                        "RibbonSeparator:hover {background: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";}"
                                            )
                    if UpdateDict:
                        newOrderList.append(button.text())

                    # there is a bug in pyqtribbon where the separator is placed in the wrong position
                    # despite the correct order of the button list.
                    # To correct this, empty and disabled buttons are added for spacing.
                    # (adding spacers did not work)
                    if float((NoSmallButtons_spacer + 1) / 3).is_integer():
                        spacer_1 = panel.addSmallButton()
                        spacer_1.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
                        spacer_1.setFixedWidth(self.iconSize)
                        spacer_1.setFixedHeight(1)
                        spacer_1.setEnabled(False)
                        spacer_1.setStyleSheet("background-color: none;border: none")
                        spacer_1.setObjectName("spacer")
                    if float((NoSmallButtons_spacer + 2) / 3).is_integer():
                        spacer_1 = panel.addSmallButton()
                        spacer_1.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
                        spacer_1.setFixedWidth(self.iconSize)
                        spacer_1.setFixedHeight(1)
                        spacer_1.setEnabled(False)
                        spacer_1.setStyleSheet("background-color: none;border: none")
                        spacer_1.setObjectName("spacer")
                        spacer_2 = panel.addSmallButton()
                        spacer_2.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
                        spacer_2.setFixedWidth(self.iconSize)
                        spacer_2.setFixedHeight(1)
                        spacer_2.setEnabled(False)
                        spacer_2.setStyleSheet("background-color: none;border: none")
                        spacer_2.setObjectName("spacer")
                    # reset the counter after a separator is added.
                    NoSmallButtons_spacer = 0
                    # Same principle for medium buttons
                    if float((NoMediumButtons_spacer-1) / 2).is_integer():
                        spacer_1 = panel.addMediumButton()
                        spacer_1.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
                        spacer_1.setFixedWidth(Parameters.ICON_SIZE_MEDIUM)
                        spacer_1.setFixedHeight(1)
                        spacer_1.setEnabled(False)
                        spacer_1.setStyleSheet("background-color: none;border: none")
                        spacer_1.setObjectName("spacer")
                    NoMediumButtons_spacer = 0
                    continue
                else:
                    try:
                        action = button.defaultAction()
                        if action is None:
                            action = QAction()
                        CommandName = button.objectName()     
                        # Make sure that the CommandName is correct                   
                        if CommandName == "qt_toolbutton_menubutton" or CommandName == "qt_toolbar_ext_button":                            
                            try:
                                CommandName = action.data()                                
                            except:  # noqa: E722
                                if Parameters.DEBUG_MODE:
                                    StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}")
                        Icon = QIcon()

                        if CommandName == "":
                            continue
                        
                        # get the action text
                        text = action.text()
                        try:
                            # If the text is not from a hardcoded dropdown:
                            if len(action.data().split(", ")) <= 1:
                                text = StandardFunctions.CommandInfoCorrections(
                                    action.data()
                                )["ActionText"]
                        except Exception:
                            pass

                        # try to get alternative text from ribbonStructure
                        try:
                            if panelName in Dict["workbenches"][workbenchName]["toolbars"]:
                                if CommandName in Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"]:
                                    if "text" in Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]:
                                        textJSON = Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["text"]

                                        # There is a bug in freecad with the comp-sketch menu hase the wrong text
                                        if (
                                            CommandName == "PartDesign_CompSketches"
                                            and Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["text"] == "Create datum"
                                        ):
                                            textJSON = "Create sketch"

                                        # Check if the original menutext is different
                                        # if so use the alternative, otherwise use original
                                        MenuName = CommandInfoCorrections(CommandName)["menuText"].replace("&", "")
                                        if (MenuName != Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["text"] and MenuName != "" and textJSON != ""):
                                            text = textJSON

                            # the text would be overwritten again when the state of the action changes
                            # (e.g. when getting enabled / disabled), therefore the action itself
                            # is manipulated.
                            action.setText(text)
                        except KeyError as e:
                            if Parameters.DEBUG_MODE is True:
                                StandardFunctions.Print(f"Ribbon UI: No alternative text!. WB={workbenchName}, cmd={action.data()}, key={e}")
                            text = action.text()
                            
                        # Try to get the icon from the stored freecad icons      
                        FirstCommand = CommandName
                        if CommandName.endswith("_ddb"):
                            FirstCommand = Dict["dropdownButtons"][CommandName][0][0]
                        FreeCAD_Icons = os.path.abspath(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons"))
                        for root, dirs, files in os.walk(FreeCAD_Icons):
                            for fileName in files:
                                if FirstCommand in fileName and "Std_Macro" not in FirstCommand:
                                    Icon.addPixmap(QPixmap(os.path.join(root, fileName)))
                                    action.setIcon(Icon)
                                    break
                        
                        # If not get the Icon from FreeCAD or the data file
                        if Icon.isNull() and "Std_Macro" not in FirstCommand:
                            pixmap = ""
                            try:
                                pixmap = Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][FirstCommand]["icon"]
                            except Exception:
                                pass
                            if action.data() is not None:
                                Icon = self.ReturnCommandIcon(action.data(), pixmap)
                            else:
                                Icon = self.ReturnCommandIcon(FirstCommand, pixmap)
                            if Icon is not None and Icon.isNull() is False:
                                action.setIcon(Icon)
                        
                        # Check if there is an Icon. if not add a replacement
                        if Icon.pixmap(64,64).toImage().bytesPerLine() < 256  and "Std_Macro" not in FirstCommand:
                            Icon = Gui.getIcon("preferences-workbenches")
                            action.setIcon(Icon)
                        
                        # Add the icon to the iconList 
                        newItem = [CommandName, Icon]
                        if newItem not in self.List_CommandIcons:
                            self.List_CommandIcons.append(newItem)

                        # get button size from ribbonStructure
                        try:
                            buttonSize = Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["size"]
                        except Exception:
                            if Parameters.DEBUG_MODE is True:
                                StandardFunctions.Print(f"Ribbon UI: an error occured with {workbenchName}:\n{traceback.format_exc()}", "Warning")
                            pass
                                                
                        # If a layout is set with a different default size, adjust the button size
                        if buttonSize == "small" and buttonSize != self.DefaultButtonStyle:
                            buttonSize = self.DefaultButtonStyle
                        if buttonSize == "" or buttonSize == "none":
                            continue

                        # Check if this is an icon only toolbar
                        IconOnly = False
                        for iconToolbar in Dict["iconOnlyToolbars"]:
                            if iconToolbar == panelName:
                                IconOnly = True

                        btn = None
                        # Make sure that no strange "&" symbols are remainging
                        action.setText(action.text().replace("&", ""))
                        if buttonSize == "small":
                            showText = Parameters.SHOW_ICON_TEXT_SMALL
                            if (
                                IconOnly is True
                                # or Parameters.USE_FC_OVERLAY is True
                            ):
                                showText = False
                            try:
                                if Parameters.BETA_FUNCTIONS_ENABLED is True:
                                    showText = Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["textEnabled"]
                            except Exception:  # noqa: BLE001, S110
                                pass
                            
                            # Make sure that the icon size is not too small
                            if Parameters.ICON_SIZE_SMALL < 16: Parameters.ICON_SIZE_SMALL = 16  # noqa: PLR1730

                            # Create a custom toolbutton
                            ButtonSize = QSize(
                                Parameters.ICON_SIZE_SMALL,
                                Parameters.ICON_SIZE_SMALL,
                            )
                            IconSize = QSize(
                                Parameters.ICON_SIZE_SMALL - 3,
                                Parameters.ICON_SIZE_SMALL - 3,
                            )
                                
                            Menu = None
                            if button.menu() is not None:
                                Menu = button.menu()
                            btn = CustomControls(
                                Text=action.text(),
                                Action=action,
                                Icon=Icon,
                                IconSize=IconSize,
                                ButtonSize=ButtonSize,
                                FontSize=Parameters.FONTSIZE_BUTTONS,
                                showText=showText,
                                setWordWrap=False,
                                ElideMode=False,
                                MaxNumberOfLines=2,
                                Menu=Menu,
                                MenuButtonSpace=self.MenuButtonSpace,
                                parent=self,
                                ButtonStyle=pyqtribbon.RibbonButtonStyle.Small
                            )
                            btn.setObjectName(CommandName)
                            # add the button as a small button
                            # layout.addWidgets(btn, "small")
                            panel.addSmallWidget(
                                btn,
                                alignment=self.ButtonAlignment,
                                fixedHeight=False,
                            ).setObjectName(CommandName)  # Set fixedheight to false. This is set in the custom widgets
                        elif buttonSize == "medium":
                            showText = Parameters.SHOW_ICON_TEXT_MEDIUM
                            if (
                                IconOnly is True
                                # or Parameters.USE_FC_OVERLAY is True
                            ):
                                showText = False
                            try:
                                if Parameters.BETA_FUNCTIONS_ENABLED is True:
                                    showText = Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["textEnabled"]
                            except Exception:
                                pass

                            # Create a custom toolbutton
                            ButtonSize = QSize(
                                Parameters.ICON_SIZE_MEDIUM,
                                Parameters.ICON_SIZE_MEDIUM,
                            )
                            IconSize = QSize(
                                Parameters.ICON_SIZE_MEDIUM - 3,
                                Parameters.ICON_SIZE_MEDIUM - 3,
                            )

                            if Parameters.LINK_ICON_SIZES is True:
                                size = (Parameters.ICON_SIZE_SMALL*1.5 )- 3
                                IconSize = QSize(size, size)
                                ButtonSize = IconSize
                                
                            Menu = None
                            if button.menu() is not None:
                                Menu = button.menu()
                            btn = CustomControls(
                                Text=action.text(),
                                Action=action,
                                Icon=Icon,
                                IconSize=IconSize,
                                ButtonSize=ButtonSize,
                                FontSize=Parameters.FONTSIZE_BUTTONS,
                                showText=showText,
                                TextPositionAlignment=Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                                setWordWrap=Parameters.WRAPTEXT_MEDIUM,
                                MaxNumberOfLines=2,
                                Menu=Menu,
                                MenuButtonSpace=self.MenuButtonSpace,
                                parent=self,
                                ButtonStyle=pyqtribbon.RibbonButtonStyle.Medium
                            )
                            btn.setObjectName(CommandName)
                            # add the button as large button
                            # layout.addWidgets(btn, "medium")
                            panel.addMediumWidget(
                                btn,
                                alignment=self.ButtonAlignment,
                                fixedHeight=False,
                            ).setObjectName(CommandName)  # Set fixedheight to false. This is set in the custom widgets
                        elif buttonSize == "large":
                            showText = Parameters.SHOW_ICON_TEXT_LARGE
                            if (
                                IconOnly is True
                                # or Parameters.USE_FC_OVERLAY is True
                            ):
                                showText = False
                            try:
                                if Parameters.BETA_FUNCTIONS_ENABLED is True:
                                    if "textEnabled" in Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]:
                                        showText = Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["textEnabled"]
                            except:  # noqa: E722
                                e = traceback.format_exc()
                                if Parameters.DEBUG_MODE is True:
                                    StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                                pass

                            # Create a custom toolbutton
                            ButtonSize = QSize(
                                Parameters.ICON_SIZE_LARGE - 3,
                                Parameters.ICON_SIZE_LARGE,
                            )
                            IconSize = QSize(
                                Parameters.ICON_SIZE_LARGE - 3,
                                Parameters.ICON_SIZE_LARGE - 3,
                            )

                            if Parameters.LINK_ICON_SIZES is True:
                                size = Parameters.ICON_SIZE_SMALL*3
                                IconSize = QSize(size -3, size - 3)
                                ButtonSize = IconSize
                            Menu = None
                            if button.menu() is not None:
                                Menu = button.menu()
                            btn = CustomControls(
                                Text=action.text(),
                                Action=action,
                                Icon=Icon,
                                IconSize=IconSize,
                                ButtonSize=ButtonSize,
                                FontSize=Parameters.FONTSIZE_BUTTONS,
                                showText=showText,
                                setWordWrap=Parameters.WRAPTEXT_LARGE,
                                MaxNumberOfLines=2,
                                Menu=Menu,
                                MenuButtonSpace=self.MenuButtonSpace,
                                parent=self,
                                ButtonStyle=pyqtribbon.RibbonButtonStyle.Large
                            )
                            btn.setObjectName(CommandName)
                            # add the button as large button
                            panel.addLargeWidget(
                                btn,
                                fixedHeight=False,
                                alignment=self.ButtonAlignment,
                            ).setObjectName(CommandName) # Set fixedheight to false. This is set in the custom widgets                            
                        else:
                            if Parameters.DEBUG_MODE is True:
                                StandardFunctions.Print(f"Ribbon UI: {action.text()} is ignored. Its size was: {buttonSize}")
                            pass
                        
                        # Set the background always to background color.
                        # Styling is managed in the custom button class
                        StyleSheet_Addition_Button = (
                            "QToolButton, QToolButton:hover {background-color: "
                            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                            + ";margin: 0px"
                            + ";spacing: 0px"
                            + ";padding: 0px"
                            + ";border: none"
                            + ";}"
                        )
                        btn.setStyleSheet(StyleSheet_Addition_Button)
                        btn.setObjectName(CommandName)
                        
                        if UpdateDict:
                            StandardFunctions.add_keys_nested_dict(Dict, ["workbenches", workbenchName, "toolbars", panelName, "commands", CommandName, "size"], endEmpty=True)
                            Dict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][CommandName]["size"] = buttonSize
                            newOrderList.append(CommandName)
  
                        # add the button text to the shadowList for checking if buttons are already there.
                        shadowList.append(CommandName)

                    except:  # noqa: E722
                        e = traceback.format_exc()
                        if Parameters.DEBUG_MODE is True:
                            StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                        continue
                
                if UpdateDict:
                    Dict["workbenches"][workbenchName]["toolbars"][panelName]["order"] = newOrderList
        
        # Set the panel title
        panel.setTitle(self.ReturnPanelTitle(panel, Dict))

        # Set the panelheight. setting the ribbonheigt, cause the first tab to be shown to large
        self.setPanelProperties(panel)
                
        # Add a checkbox to the titlebar. Used for enabling or disabling panels. Default is hidden
        titleLayout: QHBoxLayout = panel._titleLayout
        # EnableControl = QCheckBox()
        EnableControl = Toggle()
        EnableControl.setChecked(True)
        if workbenchName in Dict["workbenches"] and "toolbars" in Dict["workbenches"][workbenchName]:
            if panel.objectName() in Dict["workbenches"][workbenchName]["toolbars"]:
                if "Enabled" in Dict["workbenches"][workbenchName]["toolbars"][panel.objectName()]:
                    Enabled = Dict["workbenches"][workbenchName]["toolbars"][panel.objectName()]["Enabled"]
                    EnableControl.setChecked(bool(Enabled))
        EnableControl.setFixedWidth(36)
        EnableControl.setObjectName("EnablePanel")
        titleLayout.insertWidget(0, EnableControl)
        if showEnableControl is False:
            EnableControl.setHidden(True)

        # Setup the panelOptionButton
        panel = self.PopulateOverflowMenu(panel, ButtonList)
                
        # Add a spacer. Otherwise alignment of a panel with one button will always be to the top
        # if len(allButtons) == 1:
        spacer = QWidget()
        spacer.setObjectName("ExtraSpacer")
        spacer.setMinimumSize(0, panel.height() - panel._titleWidget.height())
        panel.addWidget(spacer, rowSpan=6)

        if panel._actionsLayout.count() > 1 or self.CustomizeEnabled:            
            return panel
        else:
            try:
                if panel.objectName() in Category.panels():
                    Category.removePanel(panel.objectName())
                    panel.deleteLater()    
                if panel.title() in Category.panels():
                    Category.removePanel(panel.title())
                    panel.deleteLater()
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI: The panel \"{panel.title()}\" did not have any buttons and is not loaded!", 'Warning')
                return None
            except:
                if Parameters.DEBUG_MODE is True: 
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                return None
        return None
    
    def CreateNewPanel(self, title, addGlobal=False):
        if title == "":
            return
        else: 
            for key in self.currentCategory().panels().keys():
                if key == f"{title}_newPanel" and addGlobal is False:
                    StandardFunctions.Mbox(translate("FreeCAD Ribbon", "This panel already exists!"))
                    return
            # If it is not a panel ment for all tabs, go here
            if addGlobal is False:
                # Create a panel by addingg it
                panel = self.currentCategory().addPanel(f"{title}_newPanel")
                panel.panelOptionButton().hide()
                panel.setTitle(title)
                panel.setObjectName(f"{title}_newPanel")
                self.setPanelProperties(panel)
                # Add a checkbox to the titlebar. Used for enabling or disabling panels. Default is hidden
                titleLayout: QHBoxLayout = panel._titleLayout
                # EnableControl = QCheckBox()
                EnableControl = Toggle()
                EnableControl.setChecked(True)                    
                EnableControl.setFixedWidth(32)
                EnableControl.setObjectName("EnablePanel")
                titleLayout.insertWidget(0, EnableControl)
                
                # Add the panels to the lest with newly added panels                
                self.AddedPanels.append(panel)
                
                # Add the new panel to the dict
                StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["newPanels", self.currentCategory().objectName(), f"{title}_newPanel"], default=[])
                self.workBenchDict["newPanels"][self.currentCategory().objectName()][f"{title}_newPanel"] = []
                # Add a parameter in the workbench section
                StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", self.currentCategory().objectName(), "toolbars", f"{title}_newPanel", "commands"], endEmpty=True)
                StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", self.currentCategory().objectName(), "toolbars", f"{title}_newPanel", "IsGlobal"], endEmpty=True)
                self.workBenchDict["workbenches"][self.currentCategory().objectName()]["toolbars"][f"{title}_newPanel"]["IsGlobal"] = False

                # Close any panel that is removed
                for panel in self.RemovedPanels:
                    if panel.objectName() == f"{title}_newPanel":
                        self.RemovedPanels.remove(panel)
                        panel.deleteLater()
                return
            # If it is a panel ment for all tabs, go here
            if addGlobal:
                # Go through all tabs
                for CategoryName, Category in self.categories().items():
                    if Category.objectName() in self.isWbLoaded and f"{title}_newPanel" not in Category.panels().keys() and len(Category.panels().keys()) > 0:                          
                        # Create a new empty panel
                        panel = RibbonPanel()                     
                        panel.panelOptionButton().hide()
                        panel.setTitle(title)
                        panel.setObjectName(f"{title}_newPanel")
                        self.setPanelProperties(panel)
                        # Add a checkbox to the titlebar. Used for enabling or disabling panels. Default is hidden
                        titleLayout: QHBoxLayout = panel._titleLayout
                        # EnableControl = QCheckBox()
                        EnableControl = Toggle()
                        EnableControl.setChecked(True)                    
                        EnableControl.setFixedWidth(32)
                        EnableControl.setObjectName("EnablePanel")
                        titleLayout.insertWidget(0, EnableControl)
                        
                        # Add the panels to the lest with newly added panels 
                        self.AddedPanels.append(panel)

                        # Add the panel
                        Category.insertWidget(panel, len(Category.panels().keys()))
                        Category.panels()[panel.objectName()] = panel
                
                # Add the new panel to the dict
                StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["newPanels", "Global", f"{title}_newPanel"], default=[])
                self.workBenchDict["newPanels"]["Global"][f"{title}_newPanel"] = []
                # Add a parameter in the workbench section
                for WorkbenchName_Key in self.workBenchDict["workbenches"].keys():
                    if "toolbars" in self.workBenchDict["workbenches"][WorkbenchName_Key]:
                        StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", WorkbenchName_Key, "toolbars", f"{title}_newPanel", "commands"], endEmpty=True)
                        StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", WorkbenchName_Key, "toolbars", f"{title}_newPanel", "IsGlobal"], endEmpty=True)
                        self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][f"{title}_newPanel"]["IsGlobal"] = bool(True)
            
                # Close any panel that is removed           
                for panel in self.RemovedPanels:
                    if panel.objectName() == f"{title}_newPanel":
                        self.RemovedPanels.remove(panel)
                        panel.deleteLater()
        return
    
    def RemovePanelFromDict(self, panel: RibbonPanel):
        WorkBenchName = self.currentCategory().objectName()
        WorkBenchTitle = self.currentCategory().title()
        
        # _newPanel
        if panel.objectName().endswith("_newPanel"):
            # Remove the panel from the workbench dict
            if WorkBenchName in self.workBenchDict["workbenches"] and "toolbars" in self.workBenchDict["workbenches"][WorkBenchName] and panel.objectName() in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]:
                if (
                    ("IsGlobal" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()] and self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["IsGlobal"] is False)
                    or "IsGlobal" not in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]
                ): 
                    orderList = []
                    if "order" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]:
                        orderList: list = self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]["order"]
                        if panel.objectName() in orderList:
                            orderList.remove(panel.objectName())
                        
                        # update the order list
                        self.workBenchDict["workbenches"][WorkBenchName]["order"] = orderList
                    
                    # Remove the panel also from the workbench dict
                    if panel.objectName() in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]:
                        if "commands" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]:
                            del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["commands"]
                        if "order" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]:
                            del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["order"]
                        if "Enabled" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]:
                            del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["Enabled"]

                        del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]

                
                    # Remove the panel from the newPanels dict
                    if WorkBenchName in self.workBenchDict["newPanels"]:
                        if panel.objectName() in self.workBenchDict["newPanels"][WorkBenchName]:
                            del self.workBenchDict["newPanels"][WorkBenchName][panel.objectName()]
                        if len(self.workBenchDict["newPanels"][WorkBenchName].keys()) == 0:
                            del self.workBenchDict["newPanels"][WorkBenchName]
                    
                    # Close the panel
                    panel.close()
                    self.RemovedPanels.append(panel)
                    return
                
                if "IsGlobal" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()] and self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["IsGlobal"] is True:         
                    Question = translate(
                        "FreeCAD Ribbon", 
                        "This panel is added to all tabs.\nDo you want to remove it from all tabs?",
                    )
                    Answer = StandardFunctions.Mbox(Question, "FreeCAD Ribbon", 1, "Question")
                    if Answer == "yes":
                        for WorkbenchName_Key in self.workBenchDict["workbenches"].keys():
                            if "toolbars" in self.workBenchDict["workbenches"][WorkbenchName_Key] and panel.objectName() in self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"]:
                                if "order" in self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"]:
                                    orderList: list = self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"]["order"]
                                    if panel.objectName() in orderList:
                                        orderList.remove(panel.objectName())
                                    
                                    # update the order list
                                    self.workBenchDict["workbenches"][WorkbenchName_Key]["order"] = orderList
                                
                                # Remove the panel also from the workbench dict
                                if panel.objectName() in self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"]:
                                    if "commands" in self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]:
                                        del self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]["commands"]
                                    if "order" in self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]:
                                        del self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]["order"]
                                    if "Enabled" in self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]:
                                        del self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]["Enabled"]

                                    del self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]
                    if Answer == "no":
                        Commands = []
                        panelList = []
                        
                        # Get a list of commands
                        if "commands" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]:
                            Commands = self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["commands"].keys()
                        
                        # Create a commandItem for the newPanel dicts
                        for Command in Commands:
                            for CommandItem in self.List_Commands:
                                if CommandItem[0] == Command:
                                    panelList.append([Command ,CommandItem[3]])
                        
                        # Remove the panel also from the current workbench dict
                        if panel.objectName() in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]:
                            if "commands" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]:
                                del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["commands"]
                            if "order" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]:
                                del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["order"]
                            if "Enabled" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]:
                                del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]["Enabled"]

                            del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]

                        for WorkbenchName_Key in self.workBenchDict["workbenches"].keys():
                            # Set the "IsGlobal" parameter to False
                            if ("toolbars" in self.workBenchDict["workbenches"][WorkbenchName_Key] 
                                and panel.objectName() in self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"] 
                                and "IsGlobal" in self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]
                            ):
                                self.workBenchDict["workbenches"][WorkbenchName_Key]["toolbars"][panel.objectName()]["IsGlobal"] = bool(False)

                            # Update the newPanels dict with a panel per workbench
                            StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["newPanels", WorkbenchName_Key, panel.objectName()], endEmpty=True)
                            self.workBenchDict["newPanels"][WorkbenchName_Key][panel.objectName()] = panelList
                                
                    # Remove the panel from the newPanels dict
                    if "Global" in self.workBenchDict["newPanels"]:
                        if panel.objectName() in self.workBenchDict["newPanels"]["Global"]:
                            del self.workBenchDict["newPanels"]["Global"][panel.objectName()]
                        if len(self.workBenchDict["newPanels"]["Global"].keys()) == 0:
                            del self.workBenchDict["newPanels"]["Global"]
                    
                    # Close the panel
                    panel.close()
                    self.RemovedPanels.append(panel)
                    
                    # Update the other tabs
                    for CategoryName, Category in self.categories().items():
                        if Category.objectName() in self.isWbLoaded and len(Category.panels().keys()) > 0 and panel.objectName() in Category.panels().keys() and Category.objectName() != self.currentCategory().objectName():
                            objPanel = Category.panel(panel.objectName())
                            # Close the old panel
                            objPanel.close()
                            # Print a message
                            StandardFunctions.Print(translate( "FreeCAD Ribbon", f"RibbonUI: {panel.objectName()} is updated for {CategoryName}"))
                    return        
            
        # _custom
        if panel.objectName().endswith("_custom"):
            if WorkBenchName in self.workBenchDict["customToolbars"]:
                if panel.objectName() in self.workBenchDict["customToolbars"][WorkBenchName]:
                    # Get the order list
                    orderList: list = self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]["order"]
                    
                    ListPanels = []
                    if "commands" in self.workBenchDict["customToolbars"][WorkBenchName][panel.objectName()]:
                        for command, toolbar in self.workBenchDict["customToolbars"][WorkBenchName][panel.objectName()]["commands"].items():
                            if toolbar not in ListPanels:
                                ListPanels.append(toolbar)

                    # Add the original panels
                    for toolbar in ListPanels:
                        TB = mw.findChildren(QToolBar, toolbar)
                        if TB is not None:
                            if toolbar in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]:
                                StandardFunctions.add_keys_nested_dict(self.workBenchDict, ["workbenches", WorkBenchName, "toolbars", toolbar, "Enabled"], endEmpty=True)
                                self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][toolbar]["Enabled"] = True
                                
                            # Create the panel based on the toolbars
                            newPanel = self.CreatePanel(workbenchName=WorkBenchName, panelName=toolbar, addPanel=False, Dict=self.workBenchDict, showEnableControl=True, ActivateButtons=True, CheckCustomPanels=False)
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
                                self.currentCategory().insertWidget(newPanel, index)
                                # Update the dict of the currentCategory with the new panel
                                self.currentCategory()._panels[newPanel.objectName()] = newPanel
                                newPanel.setVisible(True)
                    
                    # Remove the custom panel
                    #
                    # Close the panel first before removing
                    panelToRemove = self.currentCategory().panels()[panel.objectName()]                       
                    panelToRemove.close()
                    self.RemovedPanels.append(panel)
                    # # Remove it
                    # self.currentCategory().removePanel(panel.objectName())
                    
                    # Remove the custom panel from the order list
                    if panel in orderList:
                        orderList.remove(panel.objectName())

                    # remove the custom toolbar from the workbenches dict
                    del self.workBenchDict["customToolbars"][WorkBenchName][panel.objectName()]
                    
                    # Remove the panel also from the workbench dict
                    if WorkBenchName in self.workBenchDict["workbenches"]:
                        orderList = []
                        if "order" in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]:
                            orderList: list = self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]["order"]
                            if panel.objectName() in orderList:
                                orderList.remove(panel.objectName())
                            
                            # update the order list
                            if panel.objectName() in self.workBenchDict["workbenches"][WorkBenchName]:
                                self.workBenchDict["workbenches"][WorkBenchName][panel.objectName()]["order"] = orderList
                        
                        # Remove the panel also from the workbench dict
                        if panel.objectName() in self.workBenchDict["workbenches"][WorkBenchName]["toolbars"]:
                            del self.workBenchDict["workbenches"][WorkBenchName]["toolbars"][panel.objectName()]
                        
                    # Get the Dialog and remove the item from the list
                    Dialog = self.AddCommandsDialog
                    if Dialog is not None:
                        # remove the custom toolbar from the combobox
                        for i in range(Dialog.CustomToolbarSelector_CP.count()):
                            if (Dialog.CustomToolbarSelector_CP.itemText(i).split(", ")[0] + "_custom" == panel.objectName()):
                                if (Dialog.CustomToolbarSelector_CP.itemText(i).split(", ")[1] == WorkBenchTitle and Dialog.CustomToolbarSelector_CP.itemText(i).split(", ")[1] != ""):
                                    Dialog.CustomToolbarSelector_CP.removeItem(i)
                                    Dialog.CustomToolbarSelector_CP.setCurrentText(Dialog.CustomToolbarSelector_CP.itemText(i - 1))
                    
                    # Set the current text to new
                    Dialog.CustomToolbarSelector_CP.setCurrentText("New")

                    if (
                        Dialog.CustomToolbarSelector_CP.currentText()
                        == "New"
                    ):
                        Dialog.PanelSelected_CP.clear()
                        Dialog.PanelName_CP.clear()
                        
                    return
        
        # Standard panels
        if panel.objectName().endswith("_custom") is False and panel.objectName().endswith("_newPanel") is False:
            titleLayout: QHBoxLayout = panel._titleLayout
            EnableControl: Toggle = titleLayout.itemAt(0).widget()
            if EnableControl is not None:
                EnableControl.setChecked(False)
                return
        return
    
    def setPanelProperties(self, panel: RibbonPanel):
        # Test if the panel is not already deleted.
        # This is needed, if a combined panel was added and then removed by clicking cancel
        try:
            panel.objectName()
        except Exception:
            return
        # Set the panelheight. setting the ribbonheigt, cause the first tab to be shown to large
        # add an offset to make room for the panel titles and icons
        #
        # Set the font for the panel title
        Font = QFont()
        Font.setPixelSize(Parameters.FONTSIZE_PANELS)
        panel._titleLabel.setFont(Font)
        panel._titleLabel.setStyleSheet(f"color: {StyleMapping_Ribbon.ReturnStyleItem('FontColor')}")
        panel._titleWidget.setFixedHeight(QFontMetrics(Font).boundingRect(panel.title()).height())
        # Store the height, to adjust the ribbonheihgt if panel titles need to be hidden
        # self.panelTitleheight = panel._titleWidget.height()

        # Hide the panel titles
        if Parameters.HIDE_PANEL_TITLES:
            panel._titleWidget.hide()
                
        # Set the properties for the layouts
        panel._actionsLayout.setHorizontalSpacing(self.PaddingRight * 0.5)
        panel._actionsLayout.setSpacing(self.ButtonSpacing)
        panel._actionsLayout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        panel._actionsLayout.setContentsMargins(0, self.TopMargin, 3, self.BottomMargin) # Left, Top, Right, Bottom
        panel._mainLayout.setSpacing(6)
        # If the panel titles are hidden, set the panel offset value to zero
        if Parameters.HIDE_PANEL_TITLES:
            self.PanelHeightOffset = 0
        panel.setFixedHeight(self.ReturnRibbonHeight(self.PanelHeightOffset))
        # Set the ribbonheight
        self.RibbonHeight = panel.height() + self.RibbonOffset
        # Correct the width of the (hidden) option button
        OptionButton = panel.panelOptionButton()
        OptionButton.setFixedSize(Parameters.ICON_SIZE_SMALL, panel.titleHeight())
        # # Set the size policy to fixed. Otherwise resizing is not working properly
        panel.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        return
    
    def PopulateOverflowMenu(self, panel: RibbonPanel, ButtonList: list):
        # Create a list of actions from the button list
        actionList = []
        for i in range(len(ButtonList)):
            button = ButtonList[i]
            StyleSheet_Menu = (
                "* {font-size: " + str(Parameters.FONTSIZE_MENUS) + "px;}"
            )
            button.setStyleSheet(StyleSheet_Menu)
            if type(button.actions()) is list:
                if len(button.actions()) == 1:
                    actionList.append(button.actions()[0])
                if len(button.actions()) > 1:
                    actionList.append(button.actions())
            if type(button.actions()) is QAction:
                actionList.append(button.actions())
        
        # If there are actions, create an overflow menu from the panel option button
        if len(actionList) > 0:
            Menu = CustomControls.CustomOptionMenu(
                panel.panelOptionButton().menu(), actionList, self
            )
            panel.panelOptionButton().setMenu(Menu)
            StyleSheet_Menu = (
                "* {font-size: " + str(Parameters.FONTSIZE_MENUS) + "px;}"
            )
            Menu.setStyleSheet(StyleSheet_Menu)
            # Set the behavior of the option button
            panel.panelOptionButton().setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)            
            Menu = panel.panelOptionButton().menu()

            # Set the icon
            OptionButton_Icon = StyleMapping_Ribbon.ReturnStyleItem("OptionButton")
            if OptionButton_Icon is not None:
                panel.panelOptionButton().setIcon(OptionButton_Icon)
            else:
                panel.panelOptionButton().setArrowType(Qt.ArrowType.DownArrow)
                panel.panelOptionButton().setToolButtonStyle(
                    Qt.ToolButtonStyle.ToolButtonTextBesideIcon
                )
                panel.panelOptionButton().setText("more...")
                    
        panel.panelOptionButton().setFixedWidth(Parameters.ICON_SIZE_SMALL)
        panel.panelOptionButton().setFixedHeight(panel._titleWidget.height())
        # Set the background color and remove the border
        panel.panelOptionButton().setStyleSheet("RibbonPanelOptionButton{ background: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + ";border: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + ";}RibbonPanelOptionButton::hover { background: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
            + ";}"
        )
        # Remove the image to avoid double arrows
        panel.panelOptionButton().setStyleSheet(panel.panelOptionButton().styleSheet() + 
            "RibbonPanelOptionButton::menu-indicator, QToolButton::menu-indicator {image: none;}"
        )
        # Remove the tooltip
        panel.panelOptionButton().setToolTip("")
        
        # If there are no actions, hide the button
        if len(actionList) == 0:
            panel.panelOptionButton().hide()
        else:
            panel.panelOptionButton().show()
        return panel
    
    def RestoreJson(self):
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
            if SelectedFile == "":
                return
            BackupFile = os.path.join(pathBackup, SelectedFile)
            result = shutil.copy(BackupFile, JsonFile)
            StandardFunctions.Print(translate( "FreeCAD Ribbon", "Ribbon bar set back to settings from: {}" ).format(result), 'Warning')
            
            # update the ribbon structure from the backup file
            with open(BackupFile, "r") as file:
                self.ribbonStructure.update(json.load(file))
            file.close()

            message = translate("FreeCAD Ribbon", "Settings reset to {}!\nYou must restart FreeCAD for changes to take effect.").format(SelectedFile)
            StandardFunctions.RestartDialog(message=message, includeIcons=True)
        return
    
    def ReturnCommand_string(self, Dict: dict, panel: RibbonPanel, widget) -> str:
        # Define a button and a command
        button = None
        command = ""
        
        # Try to get the command from the widget
        if type(widget) is CustomControls:
            command = widget.objectName()
            if command is not None and command != "":
                return command

        # Try to get the command button. This means that the widget is a custom toolbutton
        button = widget
        if button is not None and command != "":
            command = button.defaultAction().data()
            if isinstance(button.actions(), list):
                if command is None or command == "":
                    command = button.actions()[0].objectName()
                    if command is None or command == "":
                        command = button.actions()[0].data()
            if isinstance(button.actions(), QAction):
                if command is None or command == "":
                    command = button.actions().objectName()
                    if command is None or command == "":
                        command = button.actions().data()
        if command is None or command == "":
            command = button.objectName()

        return command
    
    def RemoveButtonFromPanel(self, panel: RibbonPanel = None, widget = None):
        workbenchName = self.currentCategory().objectName()
        panelName = panel.objectName()
        
        # Get the command
        # command = self.ReturnCommand_string(Dict=self.workBenchDict, panel=panel, widget=widget.parent())
        command = widget.parent().objectName()
           
        try:
            orderList: list = self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["order"]
            if command != "" and command is not None and command in self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"]:
                self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][command]["size"] = ""

                # Remove also from the ribbon structure if it is an extra (dragged) button
                if "IsExtra" in self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"][command]:
                    try:
                        # Get the dict
                        Dict: dict = self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"]
                        # Remove the command and update the workbench dict
                        self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["commands"] = StandardFunctions.remove_keys_with_values(Dict, command)
                        # Update the order list
                        orderList.remove(command)
                        self.workBenchDict["workbenches"][workbenchName]["toolbars"][panelName]["order"] = orderList

                    except Exception:
                        pass

                # Update the global newPanels dict as well
                isGlobal = False
                if ("newPanels" in self.workBenchDict 
                    and "Global" in self.workBenchDict["newPanels"]
                    and panelName in self.workBenchDict["newPanels"]["Global"] 
                ):
                    isGlobal = True
                    cmdList: list = self.workBenchDict["newPanels"]["Global"][panelName]
                    for item in cmdList:
                        if item[0] == command:
                            cmdList.remove(item)
                    self.workBenchDict["newPanels"]["Global"][panelName] = cmdList
                    
                    # Remove the command also from the workbench dict
                    for WorkbenchName in self.workBenchDict["workbenches"]:
                        if ("toolbars" in self.workBenchDict["workbenches"][WorkbenchName] 
                            and panel.objectName() in self.workBenchDict["workbenches"][WorkbenchName]["toolbars"]
                        ):
                            if command in self.workBenchDict["workbenches"][WorkbenchName]["toolbars"][panel.objectName()]["commands"]:
                                del self.workBenchDict["workbenches"][WorkbenchName]["toolbars"][panel.objectName()]["commands"][command]
                            if ("order" in self.workBenchDict["workbenches"][WorkbenchName]["toolbars"][panel.objectName()]
                                and type(self.workBenchDict["workbenches"][WorkbenchName]["toolbars"][panel.objectName()]["order"]) is list
                                and command in self.workBenchDict["workbenches"][WorkbenchName]["toolbars"][panel.objectName()]["order"]
                            ):
                                List = self.workBenchDict["workbenches"][WorkbenchName]["toolbars"][panel.objectName()]["order"]
                                List.remove(command)
                                self.workBenchDict["workbenches"][WorkbenchName]["toolbars"][panel.objectName()]["order"] = List

                if ("newPanels" in self.workBenchDict 
                    and workbenchName in self.workBenchDict["newPanels"]
                    and panelName in self.workBenchDict["newPanels"][workbenchName] 
                ):
                    isGlobal = True
                    cmdList = self.workBenchDict["newPanels"][workbenchName][panelName]
                    for item in cmdList:
                        if item[0] == command:
                            cmdList.remove(item)
                    self.workBenchDict["newPanels"][workbenchName][panelName] = cmdList
                    
                newPanel = self.CreatePanel(workbenchName, panelName, addPanel=False, Dict=self.workBenchDict, ignoreColumnLimit=True, showEnableControl=True, enableSeparator=True, ActivateButtons=True, ActivateWorkbench=False)
                if newPanel is not None:
                    # Add the panel to the list with long panels
                    if newPanel.panelOptionButton().isVisible():
                        self.longPanels.append(newPanel)
                    # Replace the panel with the new panel
                    self.currentCategory().replacePanel(panel, newPanel)
                    # Update the dict of the currentCategory with the new panel
                    self.currentCategory()._panels[newPanel.objectName()] = newPanel
                    panel.close()
                        
                    if isGlobal is True:
                        # Update the other tabs
                        for CategoryName, Category in self.categories().items():
                            if Category.objectName() in self.isWbLoaded and len(Category.panels().keys()) > 0 and panelName in Category.panels().keys() and Category.title() != self.currentCategory().title():
                                objPanel = Category.panel(panelName)
                                # Create a new panel with the extra command
                                newPanel = self.CreatePanel(Category.objectName(), panelName, addPanel=False, Dict=self.workBenchDict, UpdateDict=False, ignoreColumnLimit=True,showEnableControl=True, enableSeparator=True, ActivateButtons=True)                              
                                # Add the panel to the list with long panels
                                if newPanel.panelOptionButton().isVisible():
                                    self.longPanels.append(newPanel)
                                # Replace the old panel with the new panel
                                Category.replacePanel(objPanel, newPanel)
                                Category.panels()[panelName] = newPanel
                                # Close the old panel
                                objPanel.close()
                                # Print a message
                                StandardFunctions.Print(translate( "FreeCAD Ribbon", f"RibbonUI: {panelName} is updated for {CategoryName}"))

            return True     
        except:  # noqa: E722
            e = traceback.format_exc()
            # if Parameters.DEBUG_MODE is True:
            StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')

        return False
    
    def RemoveButtonFromQuickAccess(self, widget: QuickAccessToolButton, pos: QPoint):
        try:
            # Get a list of all buttons
            buttonList = self._titleWidget._quickAccessToolBar.findChildren(QToolButton)
            # Start with the index at -1. This way, the index is zero based
            index = -1
            # Go through the button list. if the passed position is withing the edges of a button,
            # You got the right one
            IsDeleted = False
            for button in buttonList:
                index = index + 1
                if button.objectName() == widget.objectName():                    
                    # Map the for corners of the button to global
                    pos_tl = button.mapTo(self._titleWidget._quickAccessToolBar, button.rect().topLeft())
                    pos_tr = button.mapTo(self._titleWidget._quickAccessToolBar, button.rect().topRight())

                    # If the position of the context menu event is within the global corners
                    # delete the button
                    if pos.x() >= pos_tl.x() and pos.x() < pos_tr.x(): 
                        self.quickAccessToolBar().setMinimumWidth(self.quickAccessToolBar().width() - button.width() - 1)            
                        button.deleteLater()                                                
                        IsDeleted = True
                                
                        break
            
            if IsDeleted is True:
                # Update the quickAccessCommands list
                self.workBenchDict["quickAccessCommands"].remove(widget.objectName())
                               
            # Delete the drag indicater
            try:
                self._titleWidget._quickAccessToolBar.removeAction(self.dragAction_QuickAccess)
                self._titleWidget._quickAccessToolBar.removeAction(self.dragIndicator_QuickAccess_Action)
            except Exception:
                pass
            return True
        except Exception:
            return False
        
    def activateButtons(self):
         # Enable all buttons, so you can access them with a right click
        if self.isLoaded:
            for child in mw.findChildren(QToolButton):
                if child.objectName() !="DeleteGroupButton":
                    try:
                        for subAction in child.actions():
                            subAction.setEnabled(True)                
                    except Exception:
                        pass
                    child.setEnabled(True)      
        return
    
    def BuildQuickToolbar(self, ButtonList = []):
        # add quick access buttons
        toolBarWidth = 0
        # Add a counter to count the separators
        counter = 0
        
        OrderList = []
        for i in range(len(ButtonList)):
            commandName = ButtonList[i]
            # Define a width
            width = 0
            # set the default padding to zero
            padding = 6

            try:
                # If there is 'separator' in the commandname, add a separator
                if "separator" in commandName and i > 0 and i < len(ButtonList):
                    prevCommandName = ButtonList[i-1]
                    if "separator" in prevCommandName:
                        continue
                    # Increase the counter
                    counter = counter + 1
                    # Set the width and height
                    width = 12
                    height = self.QuickAccessButtonSize
                    # Create the separator
                    separator = QuickAccessSeparator(self.quickAccessToolBar())
                    separator.setObjectName(f"separator_{counter}")
                    separator.setFixedSize(width, height)
                    separator.setEnabled(True)
                    # Create the widget action from the separator
                    WidgetAction = QWidgetAction(self.quickAccessToolBar())
                    WidgetAction.setObjectName(f"separator_{counter}")
                    WidgetAction.setDefaultWidget(separator)
                    # Add the widgetaction to the toolbar      
                    self.quickAccessToolBar().addAction(WidgetAction)
                    # Update the toolbar width               
                    toolBarWidth = toolBarWidth + width
                    # Update the order list
                    OrderList.append(f"separator_{counter}")
                    continue
                
                # Create a button
                button = self.CreateToolBarButtonFromCommand(commandName=commandName, padding=padding)

                # Set the height of the toolbar
                self.setQuickAccessButtonHeight(self.RibbonMinimalHeight)

                # Add the button to the quickaccess toolbar as an WidgetAction. This is needed for custom widgets
                # Otherwise you cannot get the index later during drag
                #
                # Create the widget action from the button
                WidgetAction = QWidgetAction(self.quickAccessToolBar())
                WidgetAction.setObjectName(commandName)
                WidgetAction.setDefaultWidget(button)
                # Add the widgetaction to the toolbar      
                self.quickAccessToolBar().addAction(WidgetAction)
                # Update the toolbar width   
                toolBarWidth = toolBarWidth + button.width()
                # Update the order list
                OrderList.append(commandName)
            except:  # noqa: E722
                e = traceback.format_exc()
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                continue
        
        # Update the ribbon structure with the order list
        self.ribbonStructure["quickAccessCommands"] = OrderList
        return toolBarWidth
    
    def CreateToolBarButtonFromCommand(self, commandName, padding = 0, RightToolBarButton=False):
        # Define a button
        button = None

        # If it is a standard freecad button, set the command accordingly
        if commandName.endswith("_ddb") is False and "separator" not in commandName:
            try:
                # Check if the workbench is loaded. If not, actions will be an empty list
                # Find the command its workbench and activate it
                for CommandItem in self.List_Commands:
                    if CommandItem[0] == commandName:
                        if 'Standard' != CommandItem[3] and "Global" != CommandItem[3]:
                            Gui.activateWorkbench(CommandItem[3])
                        self.isWbLoaded[CommandItem[3]] = True
                        break
            except:  # noqa: E722
                e = traceback.format_exc()
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
            QuickAction = Gui.Command.get(commandName).getAction()
            if commandName.startswith("Std_Macro"):
                Button = self.CreateButtonFromCommand(commandName, False)
                QuickAction = Button.defaultAction()
                
            if type(QuickAction) is QAction:
                button = QuickAccessToolButton(Action=QuickAction, parent=self.quickAccessToolBar(), Size=self.QuickAccessButtonSize)
                    
                # Set the command as objectName for future reference
                button.setObjectName(commandName)
                return button
            if type(QuickAction) is list:
                if len(QuickAction) == 1:
                    button = QuickAccessToolButton(Action=QuickAction[0], parent=self.quickAccessToolBar(), Size=self.QuickAccessButtonSize)
                    
                    # Set the command as objectName for future reference
                    button.setObjectName(commandName)
                    return button
                    
                elif len(QuickAction) > 1:
                    # set the padding for a dropdown button
                    padding = self.PaddingRight
                    menu = QMenu()
                    menu.addActions(QuickAction)
                    if RightToolBarButton is False:
                        button = QuickAccessToolButton(Action=QuickAction[0], parent=self.quickAccessToolBar(), Menu=menu, Size=self.QuickAccessButtonSize, MenuButtonSpace=padding)
                    else:
                        button = RightToolButton(Action=QuickAction[0], parent=self.quickAccessToolBar(), Menu=menu, Size=self.QuickAccessButtonSize, MenuButtonSpace=padding)

                    # Set the command as objectName for future reference
                    button.setObjectName(commandName)
                    return button

        # If it is a custom dropdown, add the actions one by one.
        if commandName.endswith("_ddb") is True and "separator" not in commandName:
            menu = QMenu()
            # set the padding for a dropdown button
            padding = self.PaddingRight
            # Get the actions and add them one by one
            QuickAction = self.returnCustomDropDown(commandName, Dict=self.ribbonStructure)
            for action in QuickAction:
                if type(action) is list and len(action) > 0:
                    menu.addAction(action[0])
                else:
                    menu.addAction(action)
            if RightToolBarButton is False:
                button = QuickAccessToolButton(Action=QuickAction[0], parent=self.quickAccessToolBar(), Menu=menu, Size=self.QuickAccessButtonSize, MenuButtonSpace=padding)
            else:
                button = RightToolButton(Action=QuickAction[0], parent=self.quickAccessToolBar(), Menu=menu, Size=self.QuickAccessButtonSize, MenuButtonSpace=padding)

              
            # Set the command as objectName for future reference
            button.setObjectName(commandName)
            return button
        
        # if it is a separator return a separator
        if "separator" in commandName:
            width = 12
            height = self.QuickAccessButtonSize
            separator = QuickAccessSeparator(self.quickAccessToolBar())
            separator.setObjectName(commandName)
            separator.setFixedSize(width, height)
            separator.setEnabled(True)
            button = separator
        
        # Set the command as objectName for future reference
        button.setObjectName(commandName)
        return button
    
    def ExportLayout(self, WorkbenchName = "All"):
        # Update the ribbon structure file before copy
        if WorkbenchName == "All":
            # Writing to ribbonStructure.json
            JsonFile = Parameters.RIBBON_STRUCTURE_JSON
            
            with open(JsonFile, "w") as outfile:
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print("Ribbon UI: The complete layout exported as one file")
                json.dump(self.ribbonStructure, outfile, indent=4)
            
            FileName = StandardFunctions.GetFileDialog(
                Filter="RibbonStructure (*.json)",
                parent=self,
                DefaultPath=Parameters.EXPORT_LOCATION,
                SaveAs=True,
            )
            if FileName != "":
                shutil.copy(Parameters.RIBBON_STRUCTURE_JSON, FileName)
        
        if WorkbenchName == "All_SeparateFiles":
            path = StandardFunctions.GetFolder(DefaultPath=Parameters.EXPORT_LOCATION)
            for Workbench in self.ribbonStructure["workbenches"]:
                WorkbenchDict = {}
                IsEmpty = True
                if "workbenches" in self.ribbonStructure and Workbench in self.ribbonStructure["workbenches"]:
                    StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["workbenches", Workbench], endEmpty=True)
                    WorkbenchDict["workbenches"][Workbench] = self.ribbonStructure["workbenches"][Workbench]
                    IsEmpty = False
                    
                if "customToolbars" in self.ribbonStructure and Workbench in self.ribbonStructure["customToolbars"]:
                    StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["customToolbars", Workbench], endEmpty=True)
                    WorkbenchDict["customToolbars"][Workbench] = self.ribbonStructure["customToolbars"][Workbench]
                    IsEmpty = False
                    
                if IsEmpty is False:
                    FileName = os.path.join(path, Workbench + ".json")
                    if FileName != "":
                        with open(FileName, "w") as outfile:
                            if Parameters.DEBUG_MODE:
                                StandardFunctions.Print(f"Ribbon UI: {WorkbenchName} layout exported")
                            json.dump(WorkbenchDict, outfile, indent=4)
            
                
        if WorkbenchName != "":
            WorkbenchDict = {}
            IsEmpty = True
            if "workbenches" in self.ribbonStructure and WorkbenchName in self.ribbonStructure["workbenches"]:
                StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["workbenches", WorkbenchName], endEmpty=True)
                WorkbenchDict["workbenches"][WorkbenchName] = self.ribbonStructure["workbenches"][WorkbenchName]
                IsEmpty = False
                
            if "customToolbars" in self.ribbonStructure and WorkbenchName in self.ribbonStructure["customToolbars"]:
                StandardFunctions.add_keys_nested_dict(WorkbenchDict, ["customToolbars", WorkbenchName], endEmpty=True)
                WorkbenchDict["customToolbars"][WorkbenchName] = self.ribbonStructure["customToolbars"][WorkbenchName]
                IsEmpty = False
                
            if IsEmpty is False:
                FileName = StandardFunctions.GetFileDialog(
                    Filter=f"{WorkbenchName}.json (*.json)",
                    parent=self,
                    DefaultPath=Parameters.EXPORT_LOCATION,
                    SaveAs=True,
                )
                if FileName != "":
                    with open(FileName, "w") as outfile:
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI: {WorkbenchName} layout exported")
                        json.dump(WorkbenchDict, outfile, indent=4)
        return
    
    def ImportLayout(self):
        JsonFile = StandardFunctions.GetFileDialog(
            Filter="RibbonStructure (*.json)",
            parent=self,
            DefaultPath=Parameters.IMPORT_LOCATION,
            SaveAs=False,
        )
        if JsonFile != "":
            self.ReadJson(Section="All", JsonFile=JsonFile)
        
        return
    
    def ImportLayout_WorkBench(self, WorkbenchName = ""):
        JsonFile = StandardFunctions.GetFileDialog(
            Filter="RibbonStructure (*.json)",
            parent=self,
            DefaultPath=Parameters.IMPORT_LOCATION,
            SaveAs=False,
        )
        if WorkbenchName == "" or type(WorkbenchName)  != str:
            WorkbenchName = self.currentCategory().objectName()

        if JsonFile != "":
            JsonFile = open(JsonFile)
            data = json.load(JsonFile)

            if "workbenches" in data and WorkbenchName in data["workbenches"]:
                # Add a key if not present
                self.ribbonStructure["workbenches"][WorkbenchName] = data["workbenches"][WorkbenchName]
                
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
                    json.dump(self.ribbonStructure, outfile, indent=4)
                    
                StandardFunctions.RestartDialog(includeIcons=True)
        return
    
    def ReadJson(self, Section="All", JsonFile=""):
        # Open the JsonFile and load the data
        data = {}
        try:
            if JsonFile != "":
                JsonFile = open(JsonFile)
                data = json.load(JsonFile)
            else:
                data = self.ribbonStructure
        except Exception:
            JsonFile = open(Parameters.RIBBON_STRUCTURE_JSON)
            data = json.load(JsonFile)
                
        # Get all the ignored toolbars
        if (Section == "ignoredToolbars" or Section == "All") and "ignoredToolbars" in data:
            self.ribbonStructure["ignoredToolbars"] = data["ignoredToolbars"]

        # Get all the icon only toolbars
        if (Section == "iconOnlyToolbars" or Section == "All") and "iconOnlyToolbars" in data:
            self.ribbonStructure["iconOnlyToolbars"] = data["iconOnlyToolbars"]

        # Get all the quick access command
        if (Section == "quickAccessCommands" or Section == "All") and "quickAccessCommands" in data:
            self.ribbonStructure["quickAccessCommands"] = data["quickAccessCommands"]

        # Get all the ignored workbenches
        if (Section == "ignoredWorkbenches" or Section == "All") and "ignoredWorkbenches" in data:
            self.ribbonStructure["ignoredWorkbenches"] = data["ignoredWorkbenches"]

        # Get all the custom toolbars
        if (Section == "customToolbars" or Section == "All") and "customToolbars" in data:
            self.ribbonStructure["customToolbars"] = data["customToolbars"]

        # Get all the dropdown buttons
        if (Section == "dropdownButtons" or Section == "All") and "dropdownButtons" in data:
            self.ribbonStructure["dropdownButtons"] = data["dropdownButtons"]

        # Get all the new toolbars
        if (Section == "newPanels" or Section == "All") and "newPanels" in data:
            self.ribbonStructure["newPanels"] = data["newPanels"]
            
        # Get toolbar states
        if (Section == "ToolBarStates" or Section == "All") and "ToolBarStates" in data:
            self.ribbonStructure["ToolBarStates"] = data["ToolBarStates"]
            
        # Get all the new toolbars
        if (Section == "PanelStates" or Section == "All") and "PanelStates" in data:
            self.ribbonStructure["PanelStates"] = data["PanelStates"]
            
        # Get all the new toolbars
        if (Section == "tabGroups" or Section == "All") and "tabGroups" in data:
            self.ribbonStructure["tabGroups"] = data["tabGroups"]
            
        # Get the dict with the customized date for the buttons
        if (Section == "workbenches" or Section == "All") and "workbenches" in data:
            self.ribbonStructure["workbenches"] = data["workbenches"]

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
            json.dump(self.ribbonStructure, outfile, indent=4)
            
        StandardFunctions.RestartDialog(includeIcons=True)
        return
    # endregion

    # region - Titlebar functions
    def CloseFreeCAD(self):
        App.saveParameter("System parameter")
        App.saveParameter("User parameter")
        Timer.setSingleShot(True)
        Timer.start(1000)
        
        mw.close()
        return

    def MinimizeFreeCAD(self):
        mw.showMinimized()
        return

    def RestoreFreeCAD(self, event):
        # This function only works when evertyhing is loaded.
        # if self.isLoaded:
        StatusBarState = mw.findChild(QStatusBar, "statusBar").isVisible()
        # Get the style and restore button
        RestoreButton: QToolButton = self.rightToolBar().findChildren(
            QToolButton, "RestoreButton"
        )[0]
        # If the mainwindow is maximized, set the mainwindow to normal, set a size and icon
        if mw.isMaximized() is True:
            try:
                # Set the main window to normal
                mw.setWindowState(Qt.WindowState.WindowNoState)
                mw.showNormal()
                # Set the statusbar again if it was enabled
                mw.statusBar().setVisible(StatusBarState)
                # Resize the mainwindow to be smaller than the screen
                mw.resize(mw.width() - 50, mw.height() - 50)
                mw.move(50, 50)
                mw.adjustSize()
                RestoreButton.clearFocus()
            except Exception:
                pass
            return
        # if the mainwindow is normal, maximize it
        if mw.isMaximized() is False:
            try:
                # Set the main window maximized
                mw.setWindowState(Qt.WindowState.WindowMaximized)
                mw.showMaximized()
                # Set the statusbar again if it was enabled
                mw.statusBar().setVisible(StatusBarState)
                RestoreButton.clearFocus()
            except Exception:
                pass
            return
        return

    def ToggleFullScreen(self):
        if mw.isFullScreen():
            mw.showMaximized()
            return
        if mw.isFullScreen() is False:
            mw.showFullScreen()
            return

    def ToggleMenuBar(self):
        MenuBar = mw.menuBar()
        if MenuBar.isVisible():
            MenuBar.hide()
            return
        if MenuBar.isVisible() is False:
            MenuBar.show()
            return
        
    # endregion

    # region - Function for data files updates
    def CheckDataFile(self):
        Data = {}
        if self.isLoaded:
            DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
            if os.path.exists(DataFile) is False:
                Question = translate(
                    "FreeCAD Ribbon",
                    "The first time, a data file must be generated!\n"
                    + "It is important to create a data file to avoid any issues.\n"
                    + f"Open the layout menu ({self.LayoutMenuShortCut}) and click on 'Reload workbenches'.",
                )
                StandardFunctions.Mbox(text=Question, title="FreeCAD Ribbon", style=30)
                return
            if os.path.exists(DataFile) is True:
                # read ribbon structure from JSON file
                with open(DataFile, "r") as file:
                    Data.update(json.load(file))
                file.close()

            # Add the most important checks on startup.
            # Less important ones will be done when opening the Layout menu
            DataUpdateNeeded = False
            try:
                FileVersion = Data["dataVersion"]
                if FileVersion != self.DataFileVersion:
                    DataUpdateNeeded = True
            except Exception:
                DataUpdateNeeded = True
            if DataUpdateNeeded is True:
                Question = translate(
                    "FreeCAD Ribbon",
                    "The current data file is based on an older format!\n"
                    + "It is important to update the data file to avoid any issues.\n"
                    + f"Open the layout menu ({self.LayoutMenuShortCut}) and click on 'Reload workbenches'.",
                )
                StandardFunctions.Mbox(text=Question, title="FreeCAD Ribbon", style=30)
        return True
    
    def UpdateToolBar_Keys(self, WorkBenchName="", Dict = ribbonStructure,  skipIdCheck = False):
        """
        Update the ribbonstructure with updated toolbar names 
        Only when cases are changed but the names are equal
        """        
        try:
            if WorkBenchName == "":
                WorkBenchName = self.tabBar().tabData(self.tabBar().currentIndex())
            if WorkBenchName is None or WorkBenchName == "":
                return
            
            # Activate the workbench
            Gui.activateWorkbench(WorkBenchName)
            BackUpDict = Dict.copy()
                    
            # Define a temparory dict and list for workbench dict and order list
            tempDict = {}
            tempList = []
            # Get the toolbar dict of the workbench
            wbToolbars = Gui.getWorkbench(WorkBenchName).getToolbarItems()
            
            # Check if the Dict needs updated
            if "workbenches" in Dict and WorkBenchName in Dict["workbenches"] and "toolbars" in Dict["workbenches"][WorkBenchName]:
                for ToolbarName, commands in Dict["workbenches"][WorkBenchName]["toolbars"].items():
                    # Go through the toolbars if name is not 'order' or 'enabled'
                    if ToolbarName != "order":
                        # If the Toolbar in the toolbar dict is equal to the name in the ribbonstructure when set to lower case
                        # update the temporary dict with the structure of the ribbonstructure, but with the name from the toolbar dict.
                        # This updates the ribbonstructure when toolbarnames are changed with upper and/or lower cases
                        for Toolbar in wbToolbars.keys():
                            if Toolbar.lower() == ToolbarName.lower():
                                StandardFunctions.add_keys_nested_dict(tempDict, ["workbenches", WorkBenchName, "toolbars", Toolbar], endEmpty=True)
                                tempDict["workbenches"][WorkBenchName]["toolbars"][Toolbar] = commands
                        # if the toolbar in the ribbonstructure is a 'newPanel' or 'custom' just add it to the temporary dict
                        if ToolbarName.endswith("_newPanel") or ToolbarName.endswith("_custom"):
                            StandardFunctions.add_keys_nested_dict(tempDict, ["workbenches", WorkBenchName, "toolbars", ToolbarName], endEmpty=True)
                            tempDict["workbenches"][WorkBenchName]["toolbars"][ToolbarName] = Dict["workbenches"][WorkBenchName]["toolbars"][ToolbarName]                
                    # if the ToolbarName is 'order', update the orderlist with the same toolbar names
                    if ToolbarName == "order":                    
                        for item in Dict["workbenches"][WorkBenchName]["toolbars"]["order"]:
                            for Toolbar in wbToolbars.keys():
                                if Toolbar.lower() == item.lower():
                                    tempList.append(Toolbar)
                            if item.endswith("_newPanel") or item.endswith("_custom"):
                                tempList.append(item)
                                
            StandardFunctions.add_keys_nested_dict(tempDict, ["workbenches", WorkBenchName, "Enabled"], endEmpty=True)
            if WorkBenchName in Dict["workbenches"] and "Enabled" in Dict["workbenches"][WorkBenchName]:
                tempDict["workbenches"][WorkBenchName]["Enabled"] = Dict["workbenches"][WorkBenchName]["Enabled"]
            else:
                tempDict["workbenches"][WorkBenchName]["Enabled"] = True

            # Update the customToolbar dict with the latest toolbar names as well
            if "customToolbars" in Dict and WorkBenchName in Dict["customToolbars"]:
                for customToolBar in Dict["customToolbars"][WorkBenchName].keys():
                    for command, parent in Dict["customToolbars"][WorkBenchName][customToolBar]["commands"].items():
                        for Toolbar in wbToolbars.keys():
                            if parent.lower() == Toolbar.lower():
                                StandardFunctions.add_keys_nested_dict(tempDict, ["customToolbars", WorkBenchName, customToolBar, "commands", command], endEmpty=True)
                                tempDict["customToolbars"][WorkBenchName][customToolBar]["commands"][command] = Toolbar                        

            # Add the toolbar orderlist to the temporary ribbonstructure
            StandardFunctions.add_keys_nested_dict(tempDict, ["workbenches", WorkBenchName, "toolbars", "order"], endEmpty=True)
            tempDict["workbenches"][WorkBenchName]["toolbars"]["order"] = tempList

            # Update the ribbonstrucure with temporary ribbonstructure
            if "workbenches" in tempDict and WorkBenchName in tempDict["workbenches"] and "workbenches" in Dict and WorkBenchName in Dict["workbenches"]:
                Dict["workbenches"][WorkBenchName] = tempDict["workbenches"][WorkBenchName]
            if "customToolbars" in tempDict and WorkBenchName in tempDict["customToolbars"] and "customToolbars" in Dict and WorkBenchName in Dict["customToolbars"]:
                Dict["customToolbars"][WorkBenchName] = tempDict["customToolbars"][WorkBenchName]    

            # If the customize is not enabled, update the ribbonstructure.json
            if not self.CustomizeEnabled:
                # Writing to ribbonStructure.json
                JsonFile = Parameters.RIBBON_STRUCTURE_JSON
                with open(JsonFile, "w") as outfile:
                    json.dump(Dict, outfile, indent=4)
        except Exception:
            if Parameters.DEBUG_MODE is True:
                StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
            pass
        
        if Dict is None:
            return BackUpDict                
        return Dict
    
    def CleanRibbonStructure(self, Dict = ribbonStructure, WorkBenchName = "", WriteRibbonStructure = True, skipIdCheck = False):
        """
        Remove any empty or null entry or other wrong netry in the ribbonstructure.json
        """        
        # Define an new workbench dict
        workbenchDict = {}
        BackUpDict = Dict.copy()
        
        # function to correct the dic
        def UpdateDict(Dict, WorkBenchName):
            if "workbenches" in Dict and WorkBenchName in Dict["workbenches"] and "toolbars" in Dict["workbenches"][WorkBenchName]:
                for ToolBar in Dict["workbenches"][WorkBenchName]["toolbars"]:
                    if ToolBar == "order":
                        # Define a new orderlist
                        orderList = []
                        for entry in Dict["workbenches"][WorkBenchName]["toolbars"]["order"]:
                            # the entry is not None, null or empty, add it to the orderList
                            if entry is not None and entry != "null" and entry != "":
                                orderList.append(entry)
                        # Add the orderList to the workbench dicts
                        StandardFunctions.add_keys_nested_dict(workbenchDict, ["workbenches", WorkBenchName, "toolbars", "order"], endEmpty=True)
                        workbenchDict["workbenches"][WorkBenchName]["toolbars"]["order"] = orderList
                    else:
                        for item in Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar].keys():
                            # if "commands" not in Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar].keys():
                            #     continue
                            if (
                                "commands" in Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar].keys() 
                            and len(Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"])  == 0
                            ):
                                continue
                            if ("commands" not in Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar].keys()):
                                continue
                            # Filter the orderlist for commands
                            if item == "order":
                                # Define a new orderlist
                                orderList = []
                                for entry in Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["order"]:
                                    if entry is not None and entry != "null" and entry != "" and entry != "qt_toolbutton_menubutton":
                                        orderList.append(entry)
                                # Add the orderList to the workbench dicts
                                StandardFunctions.add_keys_nested_dict(workbenchDict, ["workbenches", WorkBenchName, "toolbars", ToolBar, "order"])
                                workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["order"] = orderList
                            # Filter the commands
                            if item == "commands":
                                for command in Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"].keys():
                                    if command.startswith("Std_Macro"):
                                        # Get the data from the parameters   
                                        preferences = App.ParamGet(f"User parameter:BaseApp/Macro/Macros/")                                        
                                        if command not in preferences.GetGroups():
                                            # Update the workbenchDict    
                                            workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"] = StandardFunctions.remove_keys_with_values(workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"], command)
                                    if command is not None and command != "null" and command != "" and command != "qt_toolbutton_menubutton" and "separator" not in command:
                                        StandardFunctions.add_keys_nested_dict(workbenchDict, ["workbenches", WorkBenchName, "toolbars", ToolBar, "commands", command], endEmpty=True)
                                        workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][command] = Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["commands"][command]                                
                            
                            # add the title 
                            if item == "title":
                                StandardFunctions.add_keys_nested_dict(workbenchDict, ["workbenches", WorkBenchName, "toolbars", ToolBar, "title"], default="")
                                workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["title"] = Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["title"]
                            # get the state of the toolbar
                            if item == "Enabled":
                                StandardFunctions.add_keys_nested_dict(workbenchDict, ["workbenches", WorkBenchName, "toolbars", ToolBar, "Enabled"], endEmpty=True)
                                workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["Enabled"] = Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["Enabled"]
                            # check if the toolbar is global
                            if item == "IsGlobal":
                                StandardFunctions.add_keys_nested_dict(workbenchDict, ["workbenches", WorkBenchName, "toolbars", ToolBar, "IsGlobal"], endEmpty=True)
                                List = ["Individual views", "View", "Views - Ribbon_newPanel", "Tools_newPanel"]
                                if ToolBar not in List:
                                    workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["IsGlobal"] = Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["IsGlobal"]
                                if ToolBar in List:
                                    workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["IsGlobal"] = True
                        if "IsGlobal" not in Dict["workbenches"][WorkBenchName]["toolbars"][ToolBar].keys():
                            List = ["Individual views", "View", "Views - Ribbon_newPanel","Tools_newPanel"]
                            StandardFunctions.add_keys_nested_dict(workbenchDict, ["workbenches", WorkBenchName, "toolbars", ToolBar, "IsGlobal"], endEmpty=True)
                            if ToolBar not in List:
                                workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["IsGlobal"] = bool(False)
                            if ToolBar in List:
                                workbenchDict["workbenches"][WorkBenchName]["toolbars"][ToolBar]["IsGlobal"] = bool(False)
                                            
            if "workbenches" in Dict and WorkBenchName in Dict["workbenches"]:
                StandardFunctions.add_keys_nested_dict(workbenchDict, ["workbenches", WorkBenchName, "Enabled"], endEmpty=True)
                if "Enabled" in Dict["workbenches"][WorkBenchName]:
                    workbenchDict["workbenches"][WorkBenchName]["Enabled"] = Dict["workbenches"][WorkBenchName]["Enabled"]
                else:
                    workbenchDict["workbenches"][WorkBenchName]["Enabled"] = True                    
                
        # Check if there are workbenches and toolbars in the ribbon structure
        if "workbenches" in Dict and WorkBenchName == "":
            for WorkBenchName in Dict["workbenches"]:
                UpdateDict(Dict, WorkBenchName)           
        
        Dict["workbenches"] = workbenchDict["workbenches"]
        if "workbenches" in workbenchDict and WriteRibbonStructure is True:
            JsonFile = Parameters.RIBBON_STRUCTURE_JSON
            with open(JsonFile, "w") as outfile:
                json.dump(Dict, outfile, indent=4)
        
        if "workbenches" in Dict and WorkBenchName != "":
            UpdateDict(Dict, WorkBenchName)

        if Dict is None:
            return BackUpDict
        return Dict
                                                    

    def ConvertRibbonStructure(self, checkFCVersion = True, RestartFreeCAD = False):
        # Define a result parameter
        isConverted = False
        # Get the FreeCAD Version
        version = App.Version()
      
        # Check if version is stored in the ribbon structure.
        # If so check if it is an older version.
        # If it is the same or newer version, return.
        if checkFCVersion is True:
            if "convertedWithVersion" in self.ribbonStructure:
                main = self.ribbonStructure["convertedWithVersion"][0]
                sub = self.ribbonStructure["convertedWithVersion"][1]
                patch = self.ribbonStructure["convertedWithVersion"][2]
                git_version = self.ribbonStructure["convertedWithVersion"][3]
                if main >= int(version[0]):
                    if sub >= int(version[1]):
                        if patch >= int(version[2]):
                            if git_version >= int(version[3].split(" ")[0]):
                                if Parameters.DEBUG_MODE is True:
                                    StandardFunctions.Print("Ribbon UI: No conversion of the ribbonstructure is needed")
                                return

        # Convert the commands from menu name to the command names
        #
        # Convert the custompanels
        if "customToolbars" in self.ribbonStructure:
            for WorkBenchName in self.ribbonStructure["customToolbars"]:
                for ToolbarName in self.ribbonStructure["customToolbars"][WorkBenchName]:
                    newDict = {}
                    if "commands" in self.ribbonStructure["customToolbars"][WorkBenchName][ToolbarName]:
                        currentDict: dict = self.ribbonStructure["customToolbars"][WorkBenchName][ToolbarName]["commands"]
                        for key, value in currentDict.items():
                            for CommandItem in self.List_Commands:
                                # Get the english menutext
                                MenuName = CommandItem[2]
                                # Get the translated menutext
                                MenuNameTtranslated = CommandItem[4]

                                if (MenuName.lower() == key.lower() or MenuNameTtranslated.lower() == key or CommandItem[0] == key)  and WorkBenchName == CommandItem[3]:
                                    try:
                                        Standard_Functions_Ribbon.add_keys_nested_dict(newDict, [CommandItem[0]], 1, True)
                                        newDict[CommandItem[0]] = value
                                    except:  # noqa: E722
                                        e = traceback.format_exc()
                                        if Parameters.DEBUG_MODE is True:
                                            StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                                        continue
                        self.ribbonStructure["customToolbars"][WorkBenchName][ToolbarName]["commands"] = newDict
                                    
        # Check if there are workbenches and toolbars in the ribbon structure
        if "workbenches" in self.ribbonStructure:
            for WorkBenchName in self.ribbonStructure["workbenches"]:
                if "toolbars" in self.ribbonStructure["workbenches"][WorkBenchName]:
                    for ToolBar in self.ribbonStructure["workbenches"][WorkBenchName][
                        "toolbars"
                    ]:
                        # Skip the toolbar order
                        if ToolBar != "order":
                            # If a toolbar has an order for its commands, continue
                            if (
                                "order"
                                in self.ribbonStructure["workbenches"][WorkBenchName][
                                    "toolbars"
                                ][ToolBar]
                            ):
                                # Get the current order list
                                OrderList = self.ribbonStructure["workbenches"][
                                    WorkBenchName
                                ]["toolbars"][ToolBar]["order"]
                                # Define a new list for the conversion
                                ConvertedList = []
                                # Go through the current order list if there is an datafile
                                DataFile = os.path.join(ConfigDirectory, "RibbonDataFile.dat")
                                if os.path.exists(DataFile) is True:
                                    for i in range(len(OrderList)):
                                        MenuText = OrderList[i]
                                        # if it is an separator of custom dropdown button, just added ti the coverted list.
                                        # For everything else, find the commandname in the datafile
                                        if MenuText is not None:
                                            if "separator" in MenuText or "ddb" in MenuText:
                                                ConvertedList.append(MenuText)
                                            else:
                                                for DataItem in self.List_Commands:
                                                    if DataItem[3] == WorkBenchName:
                                                        # If the data item is already converted to a command. append that to the list
                                                        if (
                                                            MenuText.lower()
                                                            == DataItem[0].lower()
                                                        ):
                                                            ConvertedList.append(DataItem[0])
                                                            break
                                                        # If the data item is still a menutext, add the command instead.
                                                        if (
                                                            MenuText.lower()
                                                            == DataItem[4].lower()
                                                        ):
                                                            ConvertedList.append(DataItem[0])
                                                            break

                                    # Update the ordered list
                                    if len(ConvertedList) > 0:
                                        self.ribbonStructure["workbenches"][WorkBenchName][
                                            "toolbars"
                                        ][ToolBar]["order"] = ConvertedList
        
        # Convert toolbar names to new names for certain WB's
        #
        # Fill the correction list -> {workbenchname [[new toolbar, old toolbar], [new toolbar, old toolbar]]}
        CorrectionList = {}
        MappingFile = os.path.join(os.path.dirname(__file__), "Toolbar name mapping.json")
        with open(MappingFile , "r") as File:
            CorrectionList.update(json.load(File))
        File.close()

        # Go through the workbenches in the json file to correct toolbar names
        for WorkBench in self.ribbonStructure["workbenches"]:
            Dict = {}
            OrderList = []
            # if the workench is in the correction list, continue
            if WorkBench in CorrectionList:
                # Get the corresponding toolbar correction list
                ToolBarCorrectionList = CorrectionList[WorkBench]
                # Go through the toolbars of the workbench in the json file
                if "toolbars" in self.ribbonStructure["workbenches"][WorkBench]:
                    for toolbar in self.ribbonStructure["workbenches"][WorkBench]["toolbars"]:
                        for ToolBarToCorrect in ToolBarCorrectionList:
                            oldToolBarName = ToolBarToCorrect[0]
                            newToolBarName = ToolBarToCorrect[1]
                            ToolBarToRemove = newToolBarName
                            if int(App.Version()[0]) == 0 or (int(App.Version()[0]) == 1 and int(App.Version()[1]) == 0):
                                if Parameters.DEBUG_MODE:
                                    StandardFunctions.Print("Ribbon UI: RibbonStructure is converted to the older standard for use with old version of Freecad")
                                ToolBarToRemove = oldToolBarName
                            
                            # If the toolbars match, update the json file
                            if newToolBarName == toolbar or oldToolBarName == toolbar:
                                Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["workbenches", WorkBench, "toolbars", ToolBarToRemove], endEmpty=True)
                                Dict["workbenches"][WorkBench]["toolbars"][ToolBarToRemove] = self.ribbonStructure["workbenches"][WorkBench]["toolbars"][toolbar]
                            # if the toolbar doesn't match and is not the order list, just add it
                            if newToolBarName != toolbar and oldToolBarName != toolbar and toolbar != "order":
                                Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["workbenches", WorkBench, "toolbars", toolbar], endEmpty=True)
                                Dict["workbenches"][WorkBench]["toolbars"][toolbar] = self.ribbonStructure["workbenches"][WorkBench]["toolbars"][toolbar]
                        # if the toolbar is the order list, update its contents
                        if toolbar == "order":
                            # Get the current orderlist
                            OrderList: list = self.ribbonStructure["workbenches"][WorkBench]["toolbars"]["order"]
                            # Go through the correction list. If the toolbar to correct is in the order list, replace it with the correction                       
                            for ToolBarToCorrect in ToolBarCorrectionList:
                                oldToolBarName = ToolBarToCorrect[0]
                                newToolBarName = ToolBarToCorrect[1]
                                if int(App.Version()[0]) == 0 or (int(App.Version()[0]) == 1 and int(App.Version()[1]) == 0):
                                    if newToolBarName in OrderList:
                                        index = OrderList.index(newToolBarName)
                                        OrderList[index] = oldToolBarName
                                        if Parameters.DEBUG_MODE:
                                            StandardFunctions.Print("Ribbon UI: RibbonStructure is converted to the older standard for use with old version of Freecad")
                                else:
                                    if oldToolBarName in OrderList:
                                        index = OrderList.index(oldToolBarName)
                                        OrderList[index] = newToolBarName
                    # If the orderlist is not empty, set the orderlist as the new order list in the ribbon structure
                    if len(OrderList) > 0:
                        Dict["workbenches"][WorkBench]["toolbars"]["order"] = OrderList
                    self.ribbonStructure["workbenches"][WorkBench]["toolbars"] = Dict["workbenches"][WorkBench]["toolbars"]
        
        # Go through the workbenches in the json file to remove old toolbars                   
        for WorkBench in self.ribbonStructure["workbenches"]:
            # if the workench is in the correction list, continue
            if WorkBench in CorrectionList:
                # Get the corresponding toolbar correction list
                ToolBarCorrectionList = CorrectionList[WorkBench]
                for ToolBarToCorrect in ToolBarCorrectionList:
                    oldToolBarName = ToolBarToCorrect[0]
                    newToolBarName = ToolBarToCorrect[1]
                    ToolBarToRemove = oldToolBarName                    
                    if int(App.Version()[0]) == 0 or (int(App.Version()[0]) == 1 and int(App.Version()[1]) == 0):
                        ToolBarToRemove = newToolBarName
                    
                    if "toolbars" in self.ribbonStructure["workbenches"][WorkBench] and ToolBarToRemove in self.ribbonStructure["workbenches"][WorkBench]["toolbars"]:
                        self.ribbonStructure["workbenches"][WorkBench]["toolbars"].pop(ToolBarToRemove)
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print("Ribbon UI: Removed new toolbars", "Log")

        # Add the version of FreeCAD on which this conversion is done, to the ribbonstructure
        # Create a key if not present
        StandardFunctions.add_keys_nested_dict(self.ribbonStructure, ["convertedWithVersion"], endEmpty=True)
        self.ribbonStructure["convertedWithVersion"] = [
            int(version[0]),
            int(version[1]),
            int(version[2]),
            int(version[3].split(" ")[0]),
        ]

        # Update the json file but make also an backup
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
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print("Ribbon UI: The ribbonStructure is updated to the latest version", "Log")
            json.dump(self.ribbonStructure, outfile, indent=4)

        if RestartFreeCAD is True:
            message = translate(
                "FreeCAD Ribbon",
                "The file containing the Ribbon layout is updated.\nYou must restart FreeCAD for changes to take effect.",
            )
            StandardFunctions.RestartDialog(message=message, includeIcons=True)

        return isConverted

    # endregion

class EventInspector_Patch_1(QObject):
    PatchApplicable = True
    dragEntered = False
    widget = None
    pos = None
    
    def eventFilter(self, obj, event: QEvent):
        # This is an alternative drop function which works only with QT6.
        # It is needed to avoid problems with older Nvidia Cards (Pascal and older) and Wayland        
        try:
            # Get the main window and the ribbon
            # if session_id == "wayland":         
            mw = Gui.getMainWindow()
            RibbonBar: ModernMenu = mw.findChild(ModernMenu, "Ribbon")  
            if (RibbonBar is not None and RibbonBar.CustomizeEnabled and self.PatchApplicable is True 
                # and platform.system() == "Linux"
            ):
                if self.dragEntered is True and QApplication.mouseButtons().value == 0:
                    self.dragEntered = False
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print("Ribbon UI: Wayland patch applied for an alternative drop event", "Log")
                    
                    if RibbonBar.dropPanelName != "":
                        RibbonBar.dropEvent(widget=self.widget)
                    RibbonBar.tabBar().setStyleSheet(
                        "QTabBar::tab {color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("FontColor")
                        + ";}"
                    )
                    
                    self.widget = None
                    self.pos = None
                    return QObject.eventFilter(self, obj, event)
            
                # Store the dragged widget
                if event.type() == QEvent.Type.DragEnter:
                    if self.dragEntered is False and self.widget is None:
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print("Wayland patch: drag entered", "Log")
                        self.dragEntered = True
                        self.widget = event.source()
                        # self.widget = self.widget.parent()
                        self.pos= event.source().pos()
                        RibbonBar.tabBar().setStyleSheet(
                            "QTabBar::tab {color: "
                            + StyleMapping_Ribbon.ReturnStyleItem("FontColor")
                            + ";}"
                        )

                        event.accept()                        
                    return QObject.eventFilter(self, obj, event)
        except Exception:  # noqa: BLE001
            if Parameters.DEBUG_MODE:
                StandardFunctions.Print(f"Ribbon UI: {traceback.format_exc()}", 'Warning')
        
        return QObject.eventFilter(self, obj, event)

class EventInspector_RibbonUI_1(QObject):   
    DataChecked = False

    def eventFilter(self, obj, event: QEvent):
        # Check the datafile version after the ribbonbar is loaded in memory
        if self.DataChecked is False:
            try:
                mw = Gui.getMainWindow()
                RibbonBar: ModernMenu = mw.findChild(ModernMenu, "Ribbon")
                
                if RibbonBar is not None and RibbonBar.isLoaded:
                    self.DataChecked = True
                    CacheFunctions.CheckDataFileVersion()        
            except:  # noqa: E722
                e = traceback.format_exc()
                if Parameters.DEBUG_MODE is True:
                    StandardFunctions.Print(f"Ribbon UI:\n{e}", 'Warning')
                self.DataChecked = True
        
        if event.type() == QEvent.Type.KeyRelease:
            try:
                # Get the main window and the ribbon
                mw = Gui.getMainWindow()
                RibbonBar: ModernMenu = mw.findChild(ModernMenu, "Ribbon")
                
                # Define variables
                Key = ""
                KeyModifier = ""
                StoredShortCutKey_Pin = "Alt+T"
                StoredShortCutKey_MenuBar = "Shift+M"
                StoredShortCutKey_CustomiseMenu = RibbonBar.LayoutMenuShortCut
                
                # if modifiers are set, store its name
                if event.modifiers():                
                    # Get the name of modifier key
                    for keyModifierName, keyModifierItem in Qt.KeyboardModifier._member_map_.items():
                        if event.modifiers() == keyModifierItem:
                            KeyModifier = keyModifierName
                # Get the key name
                for keyName, keyItem in Qt.Key._member_map_.items():
                    if event.key() == keyItem:
                        Key = keyName
                
                # Check if the shortcuts are modified by the user. if so update the variables
                try:
                    CustomShortCuts = App.ParamGet(
                        "User parameter:BaseApp/Preferences/Shortcut"
                    )
                    if "Ribbon_Pin" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Pin") != "":
                        StoredShortCutKey_Pin = CustomShortCuts.GetString("Ribbon_Pin") 
                    if "Ribbon_Menubar" in CustomShortCuts.GetStrings() and CustomShortCuts.GetString("Ribbon_Menubar") != "":
                            StoredShortCutKey_MenuBar = CustomShortCuts.GetString("Ribbon_Menubar")                   
                except:  # noqa: E722
                    if Parameters.DEBUG_MODE:
                        StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')

                # Check if the shortcut for the pin button matches the pressed key and modifier key.
                # If so, use the pin function
                if StoredShortCutKey_Pin.split("+")[0] in KeyModifier and len(StoredShortCutKey_Pin.split("+")) > 1 and StoredShortCutKey_Pin.split("+")[1] in Key:
                    RibbonBar.on_Pin_clicked()
                    return QObject.eventFilter(self, obj, event)
                else:
                    if StoredShortCutKey_Pin in Key:
                        RibbonBar.on_Pin_clicked()
                        return QObject.eventFilter(self, obj, event)
                
                # Check if the shortcut for the menubar matches the pressed key and modifier key.
                # If so, use the menubar function
                if StoredShortCutKey_MenuBar.split("+")[0] in KeyModifier and len(StoredShortCutKey_MenuBar.split("+")) > 1 and StoredShortCutKey_MenuBar.split("+")[1] in Key:
                    RibbonBar.ToggleMenuBar()
                    return QObject.eventFilter(self, obj, event)
                else:
                    if StoredShortCutKey_MenuBar in Key:
                        RibbonBar.ToggleMenuBar()
                        return QObject.eventFilter(self, obj, event)
                    
                # # Check if the shortcut for the menubar matches the pressed key and modifier key.
                # # If so, use the menubar function
                # if StoredShortCutKey_CustomiseMenu.split("+")[0] in KeyModifier and len(StoredShortCutKey_CustomiseMenu.split("+")) > 1 and StoredShortCutKey_CustomiseMenu.split("+")[1] in Key:
                #     RibbonBar.handleContextMenuAction("Start")
                # else:
                #     if StoredShortCutKey_CustomiseMenu in Key:
                #         RibbonBar.handleContextMenuAction("Start")
                #         return QObject.eventFilter(self, obj, event)
            except:  # noqa: E722
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                return False
        
        if event.type() == QEvent.Type.WindowActivate or event.type() == QEvent.Type.WindowDeactivate:
            mw = Gui.getMainWindow()
            DockWidget_Ribbon: QDockWidget = mw.findChild(QDockWidget, "Ribbon")
            if DockWidget_Ribbon is not None:
                RibbonBar: ModernMenu = mw.findChild(ModernMenu, "Ribbon")
                if DockWidget_Ribbon.isFloating() is False:
                    try:
                        DockWidget_Ribbon.setTitleBarWidget(QWidget())
                        DockWidget_Ribbon.setFixedHeight(RibbonBar.RibbonHeight)
                    except:  # noqa: E722
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')

        if event.type() == QEvent.Type.Close:
            try:
                # Get the main window and the ribbon
                mw = Gui.getMainWindow()
                RibbonBar: ModernMenu = mw.findChild(ModernMenu, "Ribbon")
                
                # Save that last tab
                preferences = App.ParamGet("User parameter:BaseApp/Preferences/General")
                preferences.SetString("LastModule", RibbonBar.currentCategory().objectName())
                            
                # Save the overlay state
                OverlayParam_Top = App.ParamGet("User parameter:BaseApp/MainWindow/DockWindows/OverlayTop")
                String = OverlayParam_Top.GetString("Widgets")
                Parameters_Ribbon.Settings.SetStringSetting("StoredOverlayState", String)
                App.saveParameter()  
                App.saveParameter("System parameter")  
                
                # Set a timer 
                Timer.setSingleShot(True)
                Timer.start(1000)

                # Store the states of the toolbars and panels
                #
                Dict = {}
                with open(Parameters.RIBBON_STRUCTURE_JSON, "r") as file:
                    Dict.update(json.load(file))
                
                # Store the state of the toolbars
                for toolbar in mw.findChildren(QToolBar):
                    toolbarName = toolbar.objectName()
                    if toolbarName == "":
                        toolbarName = toolbar.windowTitle()
                    
                    if toolbarName != "":
                        # If not present, add a dict for the toolbar states to the ribbonstructure.json
                        Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["ToolBarStates", toolbarName], endEmpty=True)
                        
                        # Get the location area of the toolbar
                        Location = "Bottom"
                        if mw.toolBarArea(toolbar) == Qt.ToolBarArea.LeftToolBarArea:
                            Location = "Left"
                        if mw.toolBarArea(toolbar) == Qt.ToolBarArea.RightToolBarArea:
                            Location = "Right"
                        # Update the ribbon structure
                        Dict["ToolBarStates"][toolbarName] = [toolbar.isVisible(), Location]
                        if toolbarName == "NxtMenuToolbar":
                            Dict["ToolBarStates"][toolbarName] = [False, Location]
                
                # Store the state of the statusbar
                # If not present, add a dict for the toolbar states to the ribbonstructure.json
                statusBar = mw.statusBar()            
                Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["ToolBarStates", statusBar.objectName()], endEmpty=True)
                Dict["ToolBarStates"][statusBar.objectName()] = [statusBar.isVisible(), "-"]
                
                # Store the state of the dockwidgets    
                for dockWidget in mw.findChildren(QDockWidget):                                    
                    dockWidget_Name = dockWidget.objectName()
                    dockWidget_Area = mw.dockWidgetArea(dockWidget)
                    tabifiedDockWidgets = []
                    tabifiedList = []
                    
                    # If not present, add a dict for the toolbar states to the ribbonstructure.json
                    Standard_Functions_Ribbon.add_keys_nested_dict(Dict, ["PanelStates", dockWidget_Name], endEmpty=True)
                    
                    tabifiedDockWidgets = mw.tabifiedDockWidgets(dockWidget)
                    
                    for tabifiedDockWidget in tabifiedDockWidgets:
                        tabifiedList.append(tabifiedDockWidget.objectName())
                    
                    if dockWidget_Area == Qt.DockWidgetArea.LeftDockWidgetArea:
                        Dict["PanelStates"][dockWidget_Name] = [dockWidget.isVisible(), "Left", tabifiedList]
                    if dockWidget_Area == Qt.DockWidgetArea.RightDockWidgetArea:
                        Dict["PanelStates"][dockWidget_Name] = [dockWidget.isVisible(), "Right", tabifiedList]
                    if dockWidget_Area == Qt.DockWidgetArea.BottomDockWidgetArea:
                        Dict["PanelStates"][dockWidget_Name] = [dockWidget.isVisible(), "Bottom", tabifiedList]
                    if dockWidget_Area == Qt.DockWidgetArea.TopDockWidgetArea:
                        Dict["PanelStates"][dockWidget_Name] = [dockWidget.isVisible(), "Top", tabifiedList]

                # Store the state of the mainwindow
                if mw.isMaximized():
                    Parameters_Ribbon.Settings.SetStringSetting("MainWindow", "Maximized")
                else:
                    Parameters_Ribbon.Settings.SetStringSetting("MainWindow", "Normal")
                
                # Writing to ribbonStructure.json
                JsonFile = Parameters.RIBBON_STRUCTURE_JSON
                with open(JsonFile, "w") as outfile:
                    json.dump(Dict, outfile, indent=4)       
            except Exception:
                pass         
          
        if event.type() == QEvent.Type.ApplicationActivated:
            mw = Gui.getMainWindow()
            mw.setWindowState(Qt.WindowState.WindowMaximized)
            Style = mw.style()
            RibbonBar: ModernMenu = mw.findChild(ModernMenu, "Ribbon")
            RestoreButton: QToolButton = RibbonBar.rightToolBar().findChildren(
                QToolButton, "RestoreButton"
            )[0]
            try:
                RestoreButton.setIcon(
                    Style.standardIcon(QStyle.StandardPixmap.SP_TitleBarNormalButton)
                )
            except:  # noqa: E722
                if Parameters.DEBUG_MODE:
                    StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                                            
            return QObject.eventFilter(self, obj, event)
        # This is a workaround for windows
        # If the window state changes and the titlebar is hidden, catch the event
        if (event.type() == QEvent.Type.WindowStateChange or event.type() == QEvent.Type.DragMove) and Parameters.HIDE_TITLEBAR_FC is True:            
            # Get the main window, its style, the ribbon and the restore button
            mw = Gui.getMainWindow()
            Style = mw.style()
            RibbonBar: ModernMenu = mw.findChild(ModernMenu, "Ribbon")
            if RibbonBar is not None:
                RestoreButton: QToolButton = RibbonBar.rightToolBar().findChildren(QToolButton, "RestoreButton")[0]
                # If the mainwindow is maximized, set the window state to maximize and set the correct icon
                if mw.isMaximized():
                    try:
                        # RestoreButton.setIcon(Style.standardIcon(QStyle.StandardPixmap.SP_TitleBarNormalButton))
                        RestoreButton.setIcon(
                            StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[2]
                        )
                    except:  # noqa: E722
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    return QObject.eventFilter(self, obj, event)
                # If the mainwindow is not maximized, set the window state to no state and set the correct icon
                if mw.isMaximized() is False:
                    try:
                        # RestoreButton.setIcon(Style.standardIcon(QStyle.StandardPixmap.SP_TitleBarMaxButton))
                        RestoreButton.setIcon(
                            StyleMapping_Ribbon.ReturnStyleItem("TitleBarButtons")[1]
                        )
                    except:  # noqa: E722
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                    # mw.setWindowState(Qt.WindowState.WindowNoState)
                    return QObject.eventFilter(self, obj, event)
        # If the event is a modfied event, update the title
        # This is done when switching from one part to another
        if (event.type() == QEvent.Type.ModifiedChange and Parameters.TOOLBAR_POSITION == 0 and Parameters.HIDE_TITLEBAR_FC is True):
            # Get the mainwindow, the ribbon and the title
            mw = Gui.getMainWindow()
            RibbonBar = mw.findChild(ModernMenu, "Ribbon")
            if RibbonBar is not None:
                title = RibbonBar.title()
                # If there is an active document, continue here
                if App.ActiveDocument is not None:
                    # Define the standard title as a prefix
                    Prefix = (
                        f"FreeCAD {App.Version()[0]}.{App.Version()[1]}.{App.Version()[2]}"
                    )
                    # if the title is not equal to the prefix with the active document label,
                    # Get the text from the active tab from the viewport and combine it with the prefix
                    # Set it as the new title
                    if title != Prefix + " - " + App.ActiveDocument.Label:
                        CentralWidget = mw.centralWidget()
                        TabBar: QTabBar = CentralWidget.findChild(QTabBar, "mdiAreaTabBar")
                        CurrentText = TabBar.tabText(TabBar.currentIndex())
                        RibbonBar.setTitle(Prefix + " - " + CurrentText)
                # If there is no active document, set just the standard title
                if App.ActiveDocument is None:
                    RibbonBar.setTitle(
                        f"FreeCAD {App.Version()[0]}.{App.Version()[1]}.{App.Version()[2]}"
                    )
                return QObject.eventFilter(self, obj, event)
        
        return False  

class run:
    """
    Activate Modern UI.
    """

    def __init__(self, name):
        """
        Constructor
        """
        if name != "NoneWorkbench":
            mw: QMainWindow = Gui.getMainWindow()
            # Disable connection after activation
            mw.workbenchActivated.disconnect(run)

            ribbon = ModernMenu()
            ribbon.setContentsMargins(0, 0, 0, 0)
            # Get the layout
            layout = ribbon.layout()
            # Set spacing and content margins to zero
            layout.setSpacing(0)
            layout.setContentsMargins(0, 0, 0, 0)
            # update the layout
            ribbon.setLayout(layout)
            ribbon.setObjectName("Ribbon")
            ribbonDock = QDockWidget()
            # set the name of the object and the window title
            ribbonDock.setObjectName("Ribbon")
            ribbonDock.setWindowTitle("Ribbon")
            # Set the titlebar to an empty widget (effectively hide it)
            ribbonDock.setTitleBarWidget(QWidget())
            ribbonDock.setContentsMargins(0, 0, 0, 0)
            ribbonDock.setWidget(ribbon)
            # Set the allowed areas to dock
            ribbonDock.setAllowedAreas(Qt.DockWidgetArea.TopDockWidgetArea|Qt.DockWidgetArea.BottomDockWidgetArea)
                                                
            # # make sure that there are no negative valules
            if Parameters.AUTOHIDE_RIBBON is True:
                ribbonDock.setMaximumHeight(ribbon.RibbonMinimalHeight)
            # Add the dockwidget to the main window
            mw.addDockWidget(Qt.DockWidgetArea.TopDockWidgetArea, ribbonDock, Qt.Orientation.Horizontal)
            # attach the ribbon to the dockwidget            
            ribbonDock.setEnabled(True)
            ribbonDock.setVisible(True)
            ribbonDock.show()

            return
