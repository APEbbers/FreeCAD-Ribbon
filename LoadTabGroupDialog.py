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
import Standard_Functions_Ribbon as StandardFunctions
from Standard_Functions_Ribbon import CommandInfoCorrections, QScopedCursorOverride, contextManager
from Parameters_Ribbon import Parameters
import FCBinding
from CustomWidgets import QuickAccessToolButton, CustomControls
import StyleMapping_Ribbon
import traceback
import platform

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
import TabGroups_ui as TabGroups_ui

# Define the translation
translate = App.Qt.translate

 # Get the main window from FreeCAD
mw = Gui.getMainWindow()

class LoadDialog(TabGroups_ui.Ui_Form):
        
    List_WorkBenchIcons = []
    ribbonStructure = {}
            
    def __init__(self, parent = None):
        super(LoadDialog, self).__init__()
        
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        # Use the icons from the Ribbon
        self.List_WorkBenchIcons = RibbonBar.List_WorkBenchIcons
        # Create a copy of the current ribbonStructure
        self.ribbonStructure = RibbonBar.ribbonStructure.copy()

        # # this will create a Qt widget from our ui file
        self.form = Gui.PySideUic.loadUi(os.path.join(pathUI, "TabGroups.ui"))
        # Set its title
        self.form.setWindowTitle(translate("FreeCAD Ribbon", "Create or modify tab groups"))
        self.form.setAcceptDrops(True)
        self.form.setObjectName("TabGroupDialog")
        
        # Make sure that the dialog stays on top
        self.form.setParent(parent)
        self.form.setWindowFlag(Qt.WindowType.CustomizeWindowHint)
        if platform.system() != "Darwin":
            self.form.setWindowFlags(Qt.WindowType.Tool| Qt.WindowType.Dialog)
        if platform.system() == "Darwin":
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
        
        # Set the deletebutton
        self.form.DeleteGroup.setIcon(QPixmap(os.path.join(os.path.dirname(__file__), "Resources", "FreeCAD Icons", "edit_Cancel.svg")))
        self.form.DeleteGroup.setFixedSize(QSize(24,24))
        self.form.DeleteGroup.setStyleSheet(
            "QPushButton { min-width: 24px;padding: 0px;margin: 0px;}"
             + "QToolTip {"
            + "background-color: #FFFFE1;"
            + "color: black;"
            + "border: black solid 1px;"
            + "border-radius: 2px;}"
        )    

        self.form.DeleteGroup.setToolTip(translate("FreeCAD Ribbon", "Remove group"))
        
        # Set the Group selector
        self.LoadControls()
        
        def GroupChanged():
            self.on_GroupSelector_currentTextChanged()
        
        self.form.GroupSelector.currentIndexChanged.connect(GroupChanged)
        
        # Set the add and remove controls
        self.form.AddWorkbench.clicked.connect(self.on_AddWorkbench_clicked)
        self.form.RemoveWorkbench.clicked.connect(self.on_RemoveWorkbench_clicked)
        self.form.CreateGroup.clicked.connect(self.on_CreateGroup_clicked)
        self.form.DeleteGroup.clicked.connect(self.on_DeleteGroup_clicked)
        
        # Set the form buttons
        self.form.Ok.clicked.connect(self.on_Ok_clicked)
        self.form.Apply.clicked.connect(lambda: self.on_Ok_clicked(True))
        self.form.Apply.setDisabled(True)
        self.form.Cancel.clicked.connect(self.on_Cancel_clicked)
        
        # Order the listWidgets
        self.form.AvailableWorkbenches.sortItems(Qt.SortOrder.AscendingOrder)
        self.form.WorkbenchList.sortItems(Qt.SortOrder.AscendingOrder)        
        return
    
    
    def LoadControls(self):
        self.form.AvailableWorkbenches.clear()    
        self.form.WorkbenchList.clear()
        
        # Load all available workbenches
        for workbenchName, workbench in Gui.listWorkbenches().items():
            WorkbenchTitle = workbench.MenuText
            if workbenchName == "NoneWorkbench":
                continue
            
            ListWidgetItem_IW = QListWidgetItem()
            ListWidgetItem_IW.setText(WorkbenchTitle)
            ListWidgetItem_IW.setData(Qt.ItemDataRole.UserRole, workbenchName)
            icon = QIcon()
            if type(workbench.Icon) == str:
                Pixmap = QPixmap(workbench.Icon)
                icon = QIcon(Pixmap)
            else:
                icon = QIcon(workbench.Icon)
            ListWidgetItem_IW.setIcon(icon)
            
            self.form.AvailableWorkbenches.addItem(ListWidgetItem_IW.clone())
            
        # load the combobox
        List = []
        for key in self.ribbonStructure["tabGroups"].keys(): List.append(key)
        List.sort()
        for tabGroup in List:
            if tabGroup != translate("FreeCAD Ribbon", "All"):
                self.form.GroupSelector.addItem(tabGroup)
        self.form.GroupSelector.addItem(translate("FreeCAD Ribbon", "New"))
                
        # Fill the workbench list based on the current selected group
        for tabGroup, workbenchNames in self.ribbonStructure["tabGroups"].items():
            if tabGroup == self.form.GroupSelector.currentText():
                for workbenchName in workbenchNames:
                    try:
                        workbench = Gui.getWorkbench(workbenchName)
                        WorkbenchTitle = workbench.MenuText
                
                        ListWidgetItem_IW = QListWidgetItem()
                        ListWidgetItem_IW.setText(WorkbenchTitle)
                        ListWidgetItem_IW.setData(Qt.ItemDataRole.UserRole, workbenchName)
                        icon = QIcon()
                        if type(workbench.Icon) == str:
                            Pixmap = QPixmap(workbench.Icon)
                            icon = QIcon(Pixmap)
                        else:
                            icon = QIcon(workbench.Icon)
                        ListWidgetItem_IW.setIcon(icon)
                        
                        self.form.WorkbenchList.addItem(ListWidgetItem_IW.clone())
                    except Exception:
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                        pass
        
        # Set the currentText to "New"
        self.form.GroupSelector.setCurrentText(translate("FreeCAD Ribbon", "New"))
        self.form.WorkbenchList.clear()
        return
    
    def on_GroupSelector_currentTextChanged(self):
        self.form.WorkbenchList.clear()
        # If "New", is selected just clear the listwidget and return
        if self.form.GroupSelector.currentText() == translate("FreeCAD Ribbon", "New"):
            self.form.GroupName.setText("")
            return
        else: self.form.GroupName.setText(self.form.GroupSelector.currentText())
        
        # Fill the workbench list based on the current selected group
        for tabGroup, workbenchNames in self.ribbonStructure["tabGroups"].items():
            if tabGroup == self.form.GroupSelector.currentText():
                for workbenchName in workbenchNames:
                    try:
                        workbench = Gui.getWorkbench(workbenchName)
                        WorkbenchTitle = workbench.MenuText
                
                        ListWidgetItem_IW = QListWidgetItem()
                        ListWidgetItem_IW.setText(WorkbenchTitle)
                        ListWidgetItem_IW.setData(Qt.ItemDataRole.UserRole, workbenchName)
                        icon = QIcon()
                        if type(workbench.Icon) == str:
                            Pixmap = QPixmap(workbench.Icon)
                            icon = QIcon(Pixmap)
                        else:
                            icon = QIcon(workbench.Icon)
                        ListWidgetItem_IW.setIcon(icon)
                        
                        self.form.WorkbenchList.addItem(ListWidgetItem_IW.clone())
                    except Exception:
                        if Parameters.DEBUG_MODE:
                            StandardFunctions.Print(f"Ribbon UI:\n{traceback.format_exc()}", 'Warning')
                        pass 
        
        # Order the listWidgets
        self.form.WorkbenchList.sortItems(Qt.SortOrder.AscendingOrder)           
        return
    
    def on_AddWorkbench_clicked(self):
        self.AddItem(
            SourceWidget=self.form.AvailableWorkbenches,
            DestinationWidget=self.form.WorkbenchList,
        )

        # Order the listWidgets
        self.form.WorkbenchList.sortItems(Qt.SortOrder.AscendingOrder)
        
        self.form.Apply.setEnabled(True)
        return

    def on_RemoveWorkbench_clicked(self):
        self.AddItem(
            SourceWidget=self.form.WorkbenchList,
            DestinationWidget=self.form.AvailableWorkbenches,
            CheckIfInList=False
        )

        # Order the listWidgets
        self.form.WorkbenchList.sortItems(Qt.SortOrder.AscendingOrder)
        
        self.form.Apply.setEnabled(True)
        return
    
    def on_CreateGroup_clicked(self):
        # Get the selected workbenches and sort them ascending
        selectedItems = []
        for i in range(self.form.WorkbenchList.count()):
            selectedItems.append(self.form.WorkbenchList.item(i).data(Qt.ItemDataRole.UserRole))
        selectedItems.sort()
        
        # Get the ribbon
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        # Add the new group if there is an title
        GroupName = self.form.GroupName.text()
        if GroupName != "":
            self.ribbonStructure["tabGroups"][GroupName] = []
            for selectedItem in selectedItems:
                workbenchName = selectedItem      
                resultDict = RibbonBar.on_AddToGroup_Clicked(workbenchName, GroupName, self.ribbonStructure)
                if resultDict is not None:
                    self.ribbonStructure["tabGroups"][GroupName] = resultDict["tabGroups"][GroupName]
            
            # Update the group selector
            Groups = []
            for i in range(self.form.GroupSelector.count()):
                if self.form.GroupSelector.itemText(i) != translate("FreeCAD Ribbon", "New"):
                    Groups.append(self.form.GroupSelector.itemText(i))
            Groups.append(GroupName)
            Groups.sort()
            self.form.GroupSelector.clear()
            for Group in Groups:
                self.form.GroupSelector.addItem(Group)
            self.form.GroupSelector.addItem(translate("FreeCAD Ribbon", "New"))
            self.form.GroupSelector.setCurrentText(translate("FreeCAD Ribbon", "New"))
        
        # if the title is forgotten, send a message
        if GroupName == "":
            StandardFunctions.Mbox(
                translate("FreeCAD Ribbon", "Enter a name for your panel first!"),
                "",
                0,
                "Warning",
            )
            return
        
        self.form.Apply.setEnabled(True)
        return
    
    def on_DeleteGroup_clicked(self):
        GroupName = self.form.GroupSelector.currentText()
        
        # Remove the group from the comboBox
        self.form.GroupSelector.removeItem(self.form.GroupSelector.currentIndex())
        
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        resultDict = RibbonBar.on_Group_Delete_Clicked(GroupName, self.ribbonStructure)
        if resultDict is not None:
            self.ribbonStructure["tabGroups"] = resultDict["tabGroups"]
        
        # Set the currentText to "New"
        self.form.GroupSelector.setCurrentText( translate("FreeCAD Ribbon", "New"))
        self.form.WorkbenchList.clear()
        
        self.form.Apply.setEnabled(True)
        return
    
    def on_Ok_clicked(self, ApplyOnly=False):
        RibbonBar: FCBinding.ModernMenu = mw.findChild(FCBinding.ModernMenu, "Ribbon")
        # Update the ribbonstructure for the ribbon
        RibbonBar.ribbonStructure["tabGroups"] = self.ribbonStructure["tabGroups"]
        
        # Get the currentGroup
        currentGroup = RibbonBar.ComboBox.currentText()
        
        # Remove any group that was deleted
        for i in range(RibbonBar.ComboBox.count()):
            if RibbonBar.ComboBox.itemText(i) not in self.ribbonStructure["tabGroups"].keys():
                RibbonBar.ComboBox.removeItem(i)
        
        # Writing to ribbonStructure.json
        JsonFile = Parameters.RIBBON_STRUCTURE_JSON
        with open(JsonFile, "w") as outfile:
            json.dump(RibbonBar.ribbonStructure, outfile, indent=4)
            
        # Set the current group to "all" or update the currentGroup if still present 
        if currentGroup != translate("FreeCAD Ribbon", "All") and self.form.GroupSelector.count() > 1:
            RibbonBar.on_Group_Changed(translate("FreeCAD Ribbon", "All"))
            RibbonBar.ComboBox.setCurrentText(translate("FreeCAD Ribbon", "All"))
            for i in range(RibbonBar.ComboBox.count()):
                if RibbonBar.ComboBox.itemText(i) == currentGroup:
                    RibbonBar.on_Group_Changed(currentGroup)
                    RibbonBar.ComboBox.setCurrentText(currentGroup)
        if self.form.GroupSelector.count() <= 1:
            RibbonBar.ComboBox.clear()
            RibbonBar.ComboBox.addItem(translate("FreeCAD Ribbon", "All"), "All")
        
        if ApplyOnly:
            self.form.Apply.setDisabled(True)
        if ApplyOnly is False:
            self.form.close()
        return
    
    def on_Cancel_clicked(self):
        self.form.close()
        return
            
    # region - Helper functions
    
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
                Skip = False
                for i in range(DestinationWidget.count()):
                    if DestinationWidget.item(i).data(Qt.ItemDataRole.UserRole) == DestinationItem.data(Qt.ItemDataRole.UserRole):
                        Skip = True
                if Skip is False:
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
        
        self.form.Apply.setEnabled(True)
        return Values

    # endregion