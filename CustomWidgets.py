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
import typing
from typing import Optional, cast
import sys

from PySide.QtGui import (
    QIcon,
    QAction,
    QFontMetrics,
    QFont,
    QCursor,
    QDrag,
    QPixmap,
    QColor,
    QBrush,
    QPaintEvent,
    QPen,
    QPainter,
    QEnterEvent,   
    QKeyEvent,
    QTextOption,
    QPalette,
)
from PySide.QtWidgets import (
    QComboBox,
    QMainWindow,
    QSizePolicy,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QFrame,
    QCheckBox,
    QWidget,
    QWidgetAction,
    QLineEdit,
    QLayout,
    QGridLayout,
    QPushButton,
    QGraphicsEffect,
    QStyle,
    QApplication,
    QPlainTextEdit,
    QAbstractScrollArea,
)
from PySide.QtCore import (
    Qt,
    QSize,
    QMimeData,
    QPoint,
    QPointF,
    QRectF,
    QEasingCurve,
    QPropertyAnimation,
    QSequentialAnimationGroup,
    Slot,
    Property,
    Signal,
    QEvent,
    QObject,
)

import os
import Parameters_Ribbon
from Parameters_Ribbon import Parameters
import Standard_Functions_Ribbon as StandardFunctions
import StyleMapping_Ribbon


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


import pyqtribbon_local as pyqtribbon
from pyqtribbon_local.ribbonbar import RibbonMenu, RibbonBar
from pyqtribbon_local.panel import RibbonPanel, RibbonPanelItemWidget
from pyqtribbon_local.toolbutton import RibbonToolButton, RibbonButtonStyle
from pyqtribbon_local.separator import RibbonSeparator
from pyqtribbon_local.category import RibbonCategoryLayoutButton

translate = App.Qt.translate

mw: QMainWindow = Gui.getMainWindow()

class CustomControls(RibbonToolButton):    
    def __init__(
        self,
        Text: str,
        Action: QAction,
        Icon: QIcon,
        IconSize: QSize,
        ButtonSize: QSize,
        FontSize: int = 11,
        showText=True,
        TextAlignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter,
        TextPositionAlignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft,
        setWordWrap=True,
        ElideMode=False,
        MaxNumberOfLines=2,
        Menu: QMenu = None,
        MenuButtonSpace=10,
        parent=None,
        ButtonStyle = RibbonButtonStyle.Small,
        *args,
        **kwargs
                 ):
        QToolButton.__init__(self, *args, **kwargs)
        self.layout = QHBoxLayout(self)
        self.widget = QToolButton(self)
        self.action = Action
        self.showText = showText
        self.menu = Menu
        self.labelWidth = 0
        self.menuButtonWidth = 0
        self.ButtonStyle = ButtonStyle
        if ButtonStyle == RibbonButtonStyle.Small:
            self.widget = self.CustomToolButton(
                Text,
                Action,
                Icon,
                IconSize,
                ButtonSize,
                FontSize,
                showText,
                TextAlignment,
                TextPositionAlignment,
                setWordWrap,
                ElideMode,
                MaxNumberOfLines,
                Menu,
                MenuButtonSpace,
                parent,
                "small",
            )
            self.layout.addWidget(self.widget, 0, Qt.AlignmentFlag.AlignLeft)
        if ButtonStyle == RibbonButtonStyle.Medium:
            self.widget = self.CustomToolButton(
                Text,
                Action,
                Icon,
                IconSize,
                ButtonSize,
                FontSize,
                showText,
                TextAlignment,
                TextPositionAlignment,
                setWordWrap,
                ElideMode,
                MaxNumberOfLines,
                Menu,
                MenuButtonSpace,
                parent,
                "medium",
            )
            self.layout.addWidget(self.widget, 0, Qt.AlignmentFlag.AlignLeft)
        if ButtonStyle == RibbonButtonStyle.Large:
            self.widget = self.LargeCustomToolButton(
                Text,
                Action,
                Icon,
                IconSize,
                ButtonSize,
                FontSize,
                showText,
                TextAlignment,
                setWordWrap,
                MaxNumberOfLines,
                Menu,
                MenuButtonSpace,
                parent,                
            )
            self.layout.addWidget(self.widget, 0, Qt.AlignmentFlag.AlignLeft)
        
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.setFixedSize(self.widget.size())
          
    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.MouseButton.LeftButton:
            try:
                drag = QDrag(self)
                mime = QMimeData()
                drag.setMimeData(mime)
                pixmap = QPixmap(self.size())
                self.render(pixmap)
                drag.setPixmap(pixmap)

                drag.exec_(Qt.DropAction.MoveAction)
            except Exception as e:
                print(e)
    
                
    def actions(self):
        return self.action

    @classmethod
    def TextEnabled(self):
        
        return self.showText
    
    def returnMenu(self):
        return self.menu

    def LabelWidth(self):
        return self.labelWidth
    
    def MenuButtonWidth(self):
        return self.menuButtonWidth

    def ShowText(self, Visible: bool):
            if Visible is True:
                for child in self.widget.children():
                    if type(child) is QLabel:
                        # show the text
                        child.show()
                        return True
            return False

    @classmethod
    def LargeCustomToolButton(
        self,
        Text: str,
        Action: QAction,
        Icon: QIcon,
        IconSize: QSize,
        ButtonSize: QSize,
        FontSize: int = 11,
        showText=True,
        TextAlignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter,
        setWordWrap=True,
        MaxNumberOfLines=2,
        Menu: QMenu = None,
        MenuButtonSpace=10,
        parent=None,
    ):
        # Define the controls
        btn = QToolButton()
        CommandButton = QToolButton()
        ArrowButton = QToolButton()
        Layout = QVBoxLayout()
        Label_Text = QLabel()

        # Define the parameters
        CommandButtonHeight = 0
        TextWidth = 0
        Space = 6
        if showText is False:
            Space = 0
        # Remove any trailing spaces
        Text = Text.strip()
        # Set the icon and its size
        CommandButton.setIcon(Icon)
        CommandButton.setIconSize(IconSize.expandedTo(CommandButton.size()))
        # Set the content margins to zero
        CommandButton.setContentsMargins(0, 0, 0, 0)
        # Add a actions if there is only one
        if Menu is not None:
            if len(Menu.actions()) == 0:
                CommandButton.addAction(Action)
        CommandButton.setDefaultAction(Action)
        
        CommandButton.setObjectName("CommandButton")
        ArrowButton.setObjectName("MenuButton")

        # Define a vertical layout
        Layout = QVBoxLayout()
        # Add the command button
        Layout.addWidget(CommandButton)
        Layout.setAlignment(TextAlignment)
        # Set the content margins to zero
        Layout.setContentsMargins(0, 0, 0, 0)

        # make sure that the arrowbutton has enough space
        if MenuButtonSpace < 10:
            MenuButtonSpace = 10

        # If text must not be show, set the text to an empty string
        # Still create a label to set up the button properly
        # Determine the height of a single row
        # Set the font
        Font = QFont()
        Font.setPixelSize(FontSize)
        Label_Text.setFont(Font)
        SingleHeight = QFontMetrics(Font).boundingRect("Text").height() + 3
        Label_Text.setMinimumHeight(SingleHeight * 1)
        Label_Text.setMaximumHeight(SingleHeight * MaxNumberOfLines)
        Label_Text.setScaledContents(True)
        if Text != "":
            # Create a label with the correct properties
            Label_Text.setFrameShape(QFrame.Shape.NoFrame)
            Label_Text.setFrameShadow(QFrame.Shadow.Plain)
            Label_Text.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
            Label_Text.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            # change the menubutton space because text is included in the click area
            # if showText is True:
            #     MenuButtonSpace = 6

            # If there is no WordWrap, set the ElideMode and the max number of lines to 1.
            if setWordWrap is False:
                if "\n" in Text:
                    Text = Text.replace("\n", " ")
                # Determine the maximum length per line
                FontMetrics = QFontMetrics(Text)
                maxWidth = 0
                maxLength = 0
                for c in Text:
                    maxWidth = maxWidth + FontMetrics.horizontalAdvance(c, -1)
                    if maxWidth < ButtonSize.width():
                        maxLength = maxLength + 1
                    if maxWidth >= ButtonSize.width():
                        limit = maxLength - 3
                        Text = Text[:limit].strip() + "..."
                        break
                # Set the text with a placeholder
                Label_Text.setWordWrap(False)
                Label_Text.setText(Text)
                # Set the maximum number of lines to 1
                MaxNumberOfLines = 1
                # Set the proper alignment
                Label_Text.setAlignment(TextAlignment)

            # If wordwrap is enabled, set the text and height accordingly
            if setWordWrap is True:
                line1 = ""
                line2 = ""
                
                AllreadyWrapped = False
                if "\n" in Text:
                    AllreadyWrapped = True
                    
                # Set the wrap mode
                Label_Text.setWordWrap(True)
                # Determine the maximum length per line
                FontMetrics = QFontMetrics(Font)
                maxWidth = 0
                maxLength = 0
                for c in Text:
                    maxWidth = maxWidth + FontMetrics.horizontalAdvance(c, -1)
                    if maxWidth < ButtonSize.width():
                        maxLength = maxLength + 1
                    if maxWidth >= ButtonSize.width():
                        break
                # maxLength = maxLength + 3 
                maxLength = maxLength

                if AllreadyWrapped is False:
                    # Get the first text line
                    line1 = StandardFunctions.ReturnWrappedText(
                        Text, maxLength, MaxNumberOfLines, True
                    )[0]
                else:
                    line1 = Text.split("\n")[0]
                    
                # Set the alignment
                Label_Text.setAlignment(TextAlignment)
                # Add the line
                Label_Text.setText(line1)
                # get the text width
                TextWidth = FontMetrics.tightBoundingRect(line1).width()
                # Try to get the second line if there is one
                try:
                    if AllreadyWrapped is False:
                        line2 = StandardFunctions.ReturnWrappedText(Text, maxLength, MaxNumberOfLines, True)[1]
                    else:
                        line2 = Text.split("\n", 1)[1]
                        line2 = line2.replace("\n", " ")
                    # Set the alignment
                    Label_Text.setAlignment(TextAlignment)
                    # Add the line
                    Label_Text.setText(line1 + "\n" +line2)
                    # Update the text width if neccesary
                    if FontMetrics.tightBoundingRect(line2).width() > TextWidth:
                        TextWidth = FontMetrics.tightBoundingRect(line2).width()
                except Exception as e:
                    # Label_Text.setText(line1 + "\n   ")
                    pass
            
            Label_Text.setFixedWidth(TextWidth + 6)

            # Add the label with alignment
            Layout.addWidget(Label_Text)
            CommandButtonHeight = CommandButtonHeight - Label_Text.height()

        if Menu is not None and len(Menu.actions()) > 1:
            # Define a menu
            Menu.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            StyleSheet_Menu = (
                "QMenu::item, QMenu::menuAction, QMenuBar::item, QMenu>QLabel {font-size: "
                + str(Parameters.FONTSIZE_MENUS)
                + "px;}"
            )
            Menu.setStyleSheet(StyleSheet_Menu)
            ArrowButton.setMenu(Menu)
            ArrowButton.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            # Set the height according the space for the menubutton
            ArrowButton.setFixedHeight(MenuButtonSpace)
            # Set the arrow to none
            ArrowButton.setArrowType(Qt.ArrowType.DownArrow)
            # Set the content margins
            ArrowButton.setContentsMargins(0, 0, 0, 0)
            # Add the Arrow button to the layout
            Layout.addWidget(ArrowButton)

            # # Add the label to the area where the user can invoke the menu
            def mouseClickevent(event):
                ArrowButton.animateClick()

            Label_Text.mousePressEvent = lambda mouseClick: mouseClickevent(
                mouseClick
            )
            ArrowButton.mousePressEvent = lambda mouseClick: mouseClickevent(
                mouseClick
            )

            # Change the background color for commandbutton and label on hovering (CSS)
            def enterEventCustom(event):               
                BorderColor = StyleMapping_Ribbon.ReturnStyleItem("Border_Color")
                # if Parameters.ENABLE_BORDER_COLOR:
                #     BorderColor = Parameters.COLOR_BORDERS
                # if Parameters.BORDER_TRANSPARANT:
                #     BorderColor = StyleMapping_Ribbon.ReturnStyleItem(
                #         "Background_Color_Hover"
                #     )

                StyleSheet_Addition_Arrow= ""
                StyleSheet_Addition_Label= ""
                if showText is False:
                    StyleSheet_Addition_Arrow = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        # + ";border: 0.5px solid "
                        # + BorderColor
                        # + ";border-top: 0.5px solid "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";padding: 0px"
                        + ";}"
                        + """QToolButton::menu-indicator {
                                margin: 0px;
                                spacing: 0px;
                                padding: 0px;
                                image: none;
                                subcontrol-origin: border;
                                subcontrol-position: center top;
                            }"""
                    )
                    StyleSheet_Addition_Label = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        # + ";border: 0.5px solid "
                        # + BorderColor
                        # + ";border-bottom: 0.5px solid "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";padding: 0px"
                        + ";}"
                    )
                if showText is True:
                    StyleSheet_Addition_Arrow = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        # + ";border: 0.5px solid "
                        # + BorderColor
                        # + ";border-top: 0.5px solid "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 0px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 0px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";padding: 0px"
                        + ";}"
                        + """QToolButton::menu-indicator {
                                margin: 0px;
                                spacing: 0px;
                                padding: 0px;
                                image: none;
                                subcontrol-origin: border;
                                subcontrol-position: center top;
                            }"""
                    )
                    StyleSheet_Addition_Label = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        # + ";border: 0.5px solid "
                        # + BorderColor
                        # + ";border-bottom: 0.5px solid "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 0px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 0px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";padding: 0px"
                        + ";}"
                    )
                StyleSheet_Addition_Button = (
                    "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + ";border: "
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + ";margin: 0px"
                    + ";spacing: 0px"
                    + ";}"
                )
                btn.setStyleSheet(StyleSheet_Addition_Button)
                if ArrowButton.underMouse():
                    Label_Text.setStyleSheet(StyleSheet_Addition_Label)
                    ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow)
                if Label_Text.underMouse():
                    Label_Text.setStyleSheet(StyleSheet_Addition_Label)
                    ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow)

                if parent is not None:
                    # Set the value in the parent for detecting that the menu is entered.
                    # Needed for keeping the ribbon open while showing a dropdown menu
                    parent.MenuEntered = True

            Label_Text.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)
            ArrowButton.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)

            # restore the stylesheets on leaving
            def leaveEventCustom(event):
                StyleSheet = StyleMapping_Ribbon.ReturnStyleSheet(
                    control="toolbutton",
                    radius="2px",
                )
                StyleSheet_Addition = """QToolButton::menu-indicator {
                    image: none;
                    subcontrol-origin: border;
                    subcontrol-position: center top;
                }"""
                Label_Text.setStyleSheet(StyleSheet)
                ArrowButton.setStyleSheet(StyleSheet_Addition + StyleSheet)

                # If the menu is hidden, set the value in the parent for detecting that the menu is entered to False.
                if Menu.isHidden():
                    if parent is not None:
                        parent.MenuEntered = False

            Label_Text.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)
            ArrowButton.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)

            # Set MenuEntered to False. This allows the ribbon to fold after leaving the menu and the ribbon.
            def SetToFoldRibbon():
                if parent is not None:
                    # If the menu is hidden, set the value in the parent for detecting that the menu is entered to False.
                    parent.MenuEntered = False
                    pos = QCursor.pos()
                    if parent.geometry().contains(pos) is False:
                        parent.FoldRibbon()

            Menu.aboutToHide.connect(SetToFoldRibbon)

            CommandButtonHeight = CommandButtonHeight - ArrowButton.height()
        else:
            MenuButtonSpace = 0
            # if showText is True:
            # Create custom events
            #
            # Peform a menu click when clicked on the label
            def mouseClickevent(event):
                CommandButton.animateClick()

            Label_Text.mousePressEvent = lambda mouseClick: mouseClickevent(
                mouseClick
            )

            # Change the background color for commandbutton and label on hovering (CSS)
            def enterEventCustom(event):                
                BorderColor = StyleMapping_Ribbon.ReturnStyleItem("Border_Color")
                # if Parameters.ENABLE_BORDER_COLOR:
                #     BorderColor = Parameters.COLOR_BORDERS
                # if Parameters.BORDER_TRANSPARANT:
                #     BorderColor = StyleMapping_Ribbon.ReturnStyleItem(
                #         "Background_Color_Hover"
                #     )
                    
                StyleSheet_Addition_Command = ""
                StyleSheet_Addition_Label = ""               
                if showText is False:
                    StyleSheet_Addition_Label = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        # + ";border: 0.5px solid"
                        # + BorderColor
                        # + ";border-top: 0px solid"
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";padding: 0px"
                        + ";}"
                        + "QToolButton:disabled, QLabel:disabled {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                        # + ";border: 0.5px solid"
                        # + BorderColor
                        + ";}"
                    )
                    StyleSheet_Addition_Command = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        # + ";border: 0.5px solid"
                        # + BorderColor
                        # + ";border-bottom: 0px solid"
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";padding: 0px"
                        + ";}"
                    )
                if showText is True:
                    StyleSheet_Addition_Label = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        # + ";border: 0.5px solid"
                        # + BorderColor
                        # + ";border-top: 0px solid"
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 0px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 0px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";padding: 0px"
                        + ";}"
                        + "QToolButton:disabled, QLabel:disabled {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                        # + ";border: 0.5px solid"
                        # + BorderColor
                        + ";}"
                    )
                    StyleSheet_Addition_Command = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        # + ";border: 0.5px solid"
                        # + BorderColor
                        # + ";border-bottom: 0px solid"
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 0px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 0px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                    )
                StyleSheet_Addition_Button = (
                    "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + ";border: none"
                    # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + ";margin: 0px"
                    + ";spacing: 0px"
                    + ";}"
                )
                btn.setStyleSheet(StyleSheet_Addition_Button)
                if CommandButton.underMouse():
                    Label_Text.setStyleSheet(StyleSheet_Addition_Label)
                    CommandButton.setStyleSheet(StyleSheet_Addition_Command)
                if Label_Text.underMouse():
                    Label_Text.setStyleSheet(StyleSheet_Addition_Label)
                    CommandButton.setStyleSheet(StyleSheet_Addition_Command)

            Label_Text.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)
            CommandButton.enterEvent = lambda enterEvent: enterEventCustom(
                enterEvent
            )

            if showText is False:
                # Hide the text and set the width
                Label_Text.setHidden(True)
                TextWidth = 0

            # restore the stylesheets on leaving
            def leaveEventCustom(event):
                StyleSheet = StyleMapping_Ribbon.ReturnStyleSheet(
                    control="toolbutton",
                    radius="2px",
                )
                StyleSheet_Addition = (
                    "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    # + ";border: 0.5px solid"
                    # + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + ";}"
                )
                Label_Text.setStyleSheet(StyleSheet_Addition + StyleSheet)
                CommandButton.setStyleSheet(StyleSheet)

            Label_Text.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)
            CommandButton.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)
            # Set the tooltip for the label equeal to that of the commandbutton
            Label_Text.setToolTip(CommandButton.toolTip())

        btn.mouseMoveEvent = lambda mouseEvent: CustomControls.mouseMoveEvent(
            btn, mouseEvent
        )

        # Set the spacing to zero. If not, the CSS styling will show gaps
        Layout.setSpacing(0)
        # Add the layout to the button
        btn.setLayout(Layout)
        
        if showText is False:
            # Hide the text and set the width
            Label_Text.setHidden(True)
            TextWidth = 0

        # Set the final sizes
        width = Label_Text.width()
        if Menu is not None and len(Menu.actions()) <= 1:
            Label_Text.setFixedHeight(Label_Text.height() + MenuButtonSpace)
        # Check if the button becomes too small and if so adjust it
        iconHeight = ButtonSize.height() - Label_Text.height()
        if width <= iconHeight:
            width = iconHeight + 12
            Label_Text.setFixedWidth(width)
        
        ArrowButton.setFixedWidth(width)
        # Compensate the height when text is visible
        if showText is True:
            CommandButton.setFixedHeight(ButtonSize.height()-Label_Text.height())
        # Compensate the height when text is visible and a menu is present
        if showText is True and Menu is not None and len(Menu.actions()) > 0:
            CommandButton.setFixedHeight(ButtonSize.height()-Label_Text.height() - MenuButtonSpace + 3)
        
        btn.setFixedSize(QSize(width, ButtonSize.height()))
        
        # Set the stylesheet
        StyleSheet = StyleMapping_Ribbon.ReturnStyleSheet(
            control="toolbutton", radius="2px"
        )
        StyleSheet_Addition_Arrow = (
            "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + ";margin: 0px"
            + ";spacing: 0px"
            + ";padding: 0px"
            + ";}"
            + """QToolButton::menu-indicator {
                    margin: 0px;
                    spacing: 0px;
                    padding: 0px;
                    image: none;
                    subcontrol-origin: border;
                    subcontrol-position: center top;
                }"""
        )
        # CommandButton.setStyleSheet(StyleSheet_Addition_Command + StyleSheet)
        ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow + StyleSheet)
        CommandButton.setStyleSheet(StyleSheet)
        Label_Text.setStyleSheet(StyleSheet)
        
        # Store the widths
        self.labelWidth = width
        self.menuButtonWidth = ArrowButton.width()
        return btn

    @classmethod
    def CustomToolButton(
        self,
        Text: str,
        Action: QAction,
        Icon: QIcon,
        IconSize: QSize,
        ButtonSize: QSize,
        FontSize: int = 11,
        showText=True,
        TextAlignment=Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
        TextPositionAlignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft,
        setWordWrap=True,
        ElideMode=False,
        MaxNumberOfLines=2,
        Menu: QMenu = None,
        MenuButtonSpace=16,
        parent=None,
        ButtonStyle = "small"
    ):
        # Small buttons have no wordwrap
        if ButtonStyle == "small":
            setWordWrap= False
        
        # Define the controls
        btn = QToolButton()
        CommandButton = QToolButton()
        ArrowButton = QToolButton()
        Layout = QHBoxLayout()
        Label_Text = QLabel()
        # Set the default stylesheet
        StyleSheet_Addition_Button = (
            "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + ";border: none"
            + ";}"
        )
        btn.setStyleSheet(StyleSheet_Addition_Button)
        # Define the parameters
        TextWidth = 0
        space = 6
        # Remove any trailing spaces
        Text = Text.strip()
        # Set the buttonSize
        CommandButton.setFixedWidth(ButtonSize.width())
        # Set the icon and its size
        CommandButton.setIcon(Icon)
        CommandButton.setIconSize(IconSize)
        # Set the content margins to zero
        CommandButton.setContentsMargins(0, 0, 0, 0)
        # Add a actions if there is only one
        if Menu is not None:
            if len(Menu.actions()) == 0:
                CommandButton.addAction(Action)
        CommandButton.setDefaultAction(Action)
        
        CommandButton.setObjectName("CommandButton")
        ArrowButton.setObjectName("MenuButton")

        # Define a vertical layout
        Layout = QHBoxLayout()
        # Add the command button
        Layout.addWidget(CommandButton)
        Layout.setAlignment(TextPositionAlignment)
        Layout.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)

        # Set the content margins to zero
        Layout.setContentsMargins(0, 0, 0, 0)

        # if showText is False:
        if MenuButtonSpace < 8:
            MenuButtonSpace = 8
            
        # Set the width according the commandbutton
        ArrowButton.setFixedWidth(MenuButtonSpace)

        # If text must be shown wrapped, add a layout with label
        if Text != "":
            # Create a label
            Label_Text.setFrameShape(QFrame.Shape.NoFrame)
            Label_Text.setFrameShadow(QFrame.Shadow.Plain)
            Label_Text.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            # Label_Text.setFixedHeight(ButtonSize.height())
            # Set the font
            Font = QFont()
            Font.setPixelSize(FontSize)
            Label_Text.setFont(Font)
            FontMetrics = QFontMetrics(Font)
            if setWordWrap is True:
                line1 = ""
                line2 = ""
                
                AllreadyWrapped = False
                if "\n" in Text:
                    AllreadyWrapped = True                
                Label_Text.setWordWrap(True)
                
                # Determine the maximum length per line
                FontMetrics = QFontMetrics(Font)
                maxWidth = 0
                maxLength = 0
                for c in Text:
                    maxWidth = maxWidth + FontMetrics.horizontalAdvance(c, -1)
                    if maxWidth < ButtonSize.width() * 2:
                        maxLength = maxLength + 1
                    if maxWidth >= ButtonSize.width() * 2:
                        break
                    
                if AllreadyWrapped is False:
                    # Get the first text line
                    line1 = StandardFunctions.ReturnWrappedText(Text, maxLength, MaxNumberOfLines, True)[0]
                else:
                    line1 = Text.split("\n")[0]
                    
                # Add the line with a space to avoid te need to set spacing. (Spacing breaks the hover background)
                Label_Text.setText(" " + line1)
                # Try to get the second line if there is one
                try:
                    if AllreadyWrapped is False:
                        line2 = StandardFunctions.ReturnWrappedText(Text, maxLength, MaxNumberOfLines, True)[1]
                    else:
                        line2 = Text.split("\n", 1)[1]
                        line2 = line2.replace("\n", " ")
                    
                    # Add the line with a space to avoid te need to set spacing. (Spacing breaks the hover background)
                    Label_Text.setText(Label_Text.text() + "\n" +" " + line2)
                    if FontMetrics.tightBoundingRect(line1).width() > FontMetrics.tightBoundingRect(line2).width():
                        # Update a parameter for the width
                        TextWidth = FontMetrics.tightBoundingRect(line1).width()
                    else:
                        # Update a parameter for the width
                        TextWidth = FontMetrics.tightBoundingRect(line2).width()
                except Exception:
                    # Update a parameter for the width
                    TextWidth = FontMetrics.tightBoundingRect(line1).width()

                # Adjust the size
                Label_Text.setFixedWidth(TextWidth + space)
                # Update a parameter for the width
                TextWidth = TextWidth + space

                # # If the text is higher than the commandbutton, switch to no wrap
                # if (
                #     FontMetrics.boundingRect(line1).height() * MaxNumberOfLines
                # ) > ButtonSize.height():
                #     setWordWrap = False
                #     # reset the values
                #     TextWidth = FontMetrics.tightBoundingRect(line1).width()
                #     TextWidth = max(TextWidth, FontMetrics.tightBoundingRect(line2).width())
                #     Label_Text.setMaximumWidth(TextWidth)  # set to a extra large value to avoid clipping
                #     if Parameters.DEBUG_MODE is True:
                #         StandardFunctions.Print(
                #             "Medium button is too small for text wrap!\n wrap setting is ignored",
                #             "Warning",
                #         )

            if setWordWrap is False:
                if "\n" in Text:
                    Text = Text.replace("\n", " ")
                # if the text must be elided, return a updated text
                if ElideMode is True:
                    # Determine the maximum length per line
                    FontMetrics = QFontMetrics(Text)
                    maxWidth = 0
                    maxLength = 0
                    for c in Text:
                        maxWidth = maxWidth + FontMetrics.horizontalAdvance(c, -1)
                        if maxWidth < ButtonSize.width() * 3:
                            maxLength = maxLength + 1
                        if maxWidth >= ButtonSize.width() * 3:
                            limit = maxLength - 3
                            Text = Text[:limit].strip() + "..."
                            break
                # Set the number of lines to 1 and disable wrap
                MaxNumberOfLines = 1
                Label_Text.setWordWrap(False)
                # Add the line with a space to avoid te need to set spacing. (Spacing breaks the hover background)
                Label_Text.setText(" " + Text)
                # Update the width parameter
                TextWidth = FontMetrics.boundingRect(Text).width() + space
                Label_Text.setMaximumWidth(TextWidth)
            # Set the text alignment
            TextAlignment = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
            Label_Text.setAlignment(TextAlignment)
            # Set the margins to zero
            Label_Text.setContentsMargins(0, 0, 0, 0)
            # Add the label with alignment
            Layout.addWidget(Label_Text)

        if Menu is not None and len(Menu.actions()) > 1:
            # Define a menu
            ArrowButton.setMenu(Menu)
            Menu.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            StyleSheet_Menu = (
                "QMenu::item, QMenu::menuAction, QMenuBar::item, QMenu>QLabel {font-size: "
                + str(Parameters.FONTSIZE_MENUS)
                + "px;}"
            )
            Menu.setStyleSheet(StyleSheet_Menu)
            ArrowButton.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            # Set the height according the space for the menubutton
            ArrowButton.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
            ArrowButton.adjustSize()
            # Set the arrow to none. It will be defined via CSS
            ArrowButton.setArrowType(Qt.ArrowType.DownArrow)
            # Set the content margins
            ArrowButton.setContentsMargins(0, 0, 0, 0)
            # Add the Arrow button to the layout
            Layout.addWidget(ArrowButton)

            # Add the label to the area where the user can invoke the menu
            # Create custom events
            #
            # Peform a menu click when clicked on the label
            def mouseClickevent(event):
                ArrowButton.animateClick()

            Label_Text.mousePressEvent = lambda mouseClick: mouseClickevent(
                mouseClick
            )
            ArrowButton.mousePressEvent = lambda mouseClick: mouseClickevent(
                mouseClick
            )

            # Change the background color for commandbutton and label on hovering (CSS)
            def enterEventCustom(event):
                # if CommandButton.isEnabled() is False:
                #     return
  
                StyleSheet_Addition_Arrow = ""
                StyleSheet_Addition_Label = ""   
                if showText is False:        
                    StyleSheet_Addition_Arrow = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {"
                        + "background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                        + """QToolButton::menu-indicator, QToolButton::menu-button:hover {
                                margin: 0px;
                                spacing: 0px;
                                image: none;
                                subcontrol-origin: border;
                                subcontrol-position: center top;
                            }"""
                    )
                    StyleSheet_Addition_Label = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                    )
                if showText is True:        
                    StyleSheet_Addition_Arrow = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 0px;border-bottom-left-radius: 0px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                        + """QToolButton::menu-indicator, QToolButton::menu-button:hover {
                                margin: 0px;
                                spacing: 0px;
                                image: none;
                                subcontrol-origin: border;
                                subcontrol-position: center top;
                            }"""
                    )
                    StyleSheet_Addition_Label = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 0px;border-bottom-right-radius: 0px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                    )
                StyleSheet_Addition_Button = (
                    "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + ";margin: 0px"
                    + ";spacing: 0px"
                    + ";}"
                )
                btn.setStyleSheet(StyleSheet_Addition_Button)
                if ArrowButton.underMouse():
                    Label_Text.setStyleSheet(StyleSheet_Addition_Label)
                    ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow)
                if Label_Text.underMouse():
                    Label_Text.setStyleSheet(StyleSheet_Addition_Label)
                    ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow)

                if parent is not None:
                    # Set the value in the parent for detecting that the menu is entered.
                    # Needed for keeping the ribbon open while showing a dropdown menu
                    parent.MenuEntered = True

                Label_Text.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)
                ArrowButton.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)

            Label_Text.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)
            CommandButton.enterEvent = lambda enterEvent: enterEventCustom(
                enterEvent
            )

            # restore the stylesheets on leaving
            def leaveEventCustom(event):
                StyleSheet = StyleMapping_Ribbon.ReturnStyleSheet(
                    control="toolbutton",
                    radius="2px",
                )
                StyleSheet_Addition = """QToolButton, QToolButton:hover, QLabel, QLabel:hover, QToolButton::menu-indicator, QToolButton::menu-button:hover {
                    margin: 0px;
                    spacing: 0px;
                    image: none;
                    subcontrol-origin: border;
                    subcontrol-position: center top;
                }"""
                Label_Text.setStyleSheet(StyleSheet)
                ArrowButton.setStyleSheet(StyleSheet_Addition + StyleSheet)

                if parent is not None:
                    # If the menu is hidden, set the value in the parent for detecting that the menu is entered to False.
                    if Menu.isHidden():
                        parent.MenuEntered = False

            Label_Text.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)
            ArrowButton.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)

            # Set MenuEntered to False. This allows the ribbon to fold after leaving the menu and the ribbon.
            def SetToFoldRibbon():
                if parent is not None:
                    # If the menu is hidden, set the value in the parent for detecting that the menu is entered to False.
                    parent.MenuEntered = False
                    pos = QCursor.pos()
                    if parent.geometry().contains(pos) is False:
                        parent.FoldRibbon()

            Menu.aboutToHide.connect(SetToFoldRibbon)
        else:
            # Add the label to the area where the user can invoke the command
            def mouseClickevent(event):
                CommandButton.animateClick()

            Label_Text.mousePressEvent = lambda mouseClick: mouseClickevent(
                mouseClick
            )
            ArrowButton.mousePressEvent = lambda mouseClick: mouseClickevent(
                mouseClick
            )

            # Change the background color for commandbutton and label on hovering (CSS)
            def enterEventCustom(event):
                # if CommandButton.isEnabled() is False:
                #     return
                
                StyleSheet_Addition_Command= ""
                StyleSheet_Addition_Label= ""
                if showText is False:                    
                    StyleSheet_Addition_Label = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                    )
                    StyleSheet_Addition_Command = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                    )
                if showText is True:
                    StyleSheet_Addition_Label = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 0px;border-bottom-left-radius: 0px;"
                        + "border-top-right-radius: 2px;border-bottom-right-radius: 2px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                    )
                    StyleSheet_Addition_Command = (
                        "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                        + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                        + ";border-top-left-radius: 2px;border-bottom-left-radius: 2px;"
                        + "border-top-right-radius: 0px;border-bottom-right-radius: 0px"
                        + ";margin: 0px"
                        + ";spacing: 0px"
                        + ";}"
                    )
                StyleSheet_Addition_Button = (
                    "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + ";margin: 0px"
                    + ";spacing: 0px"
                    + ";}"
                )
                btn.setStyleSheet(StyleSheet_Addition_Button)
                if CommandButton.underMouse():
                    Label_Text.setStyleSheet(StyleSheet_Addition_Label)
                    CommandButton.setStyleSheet(StyleSheet_Addition_Command)
                if Label_Text.underMouse():
                    Label_Text.setStyleSheet(StyleSheet_Addition_Label)
                    CommandButton.setStyleSheet(StyleSheet_Addition_Command)

            Label_Text.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)
            CommandButton.enterEvent = lambda enterEvent: enterEventCustom(
                enterEvent
            )
                
            # restore the stylesheets on leaving
            def leaveEventCustom(event):
                StyleSheet = StyleMapping_Ribbon.ReturnStyleSheet(
                    control="toolbutton",
                    radius="2px",
                )
                StyleSheet_Addition = (
                    "QToolButton, QToolButton:hover, QLabel, QLabel:hover {background-color: "
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + ";}"
                )
                Label_Text.setStyleSheet(StyleSheet + StyleSheet_Addition)
                CommandButton.setStyleSheet(StyleSheet + StyleSheet_Addition)

            Label_Text.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)
            CommandButton.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)

            # Copy the tooltip from the commandbutton to the label
            Label_Text.setToolTip(CommandButton.toolTip())

            # Set the menubutton space to zero because there is no menu
            MenuButtonSpace = 0

        btn.mouseMoveEvent = lambda mouseEvent: CustomControls.mouseMoveEvent(
            btn, mouseEvent
        )
        
        # Hide the text if set in preferences
        if showText is False:
            Label_Text.setHidden(True)
            # TextWidth = 0

        # Set spacing to zero (highlight background will have gaps otherwise)
        Layout.setSpacing(0)

        # Add the layout
        btn.setLayout(Layout)
         # Set the stylesheet for the controls
        StyleSheet = StyleMapping_Ribbon.ReturnStyleSheet(control="toolbutton")
        StyleSheet_Addition_Arrow = (
            str(StyleMapping_Ribbon.ReturnStyleSheet(control="toolbutton")) +
            "QToolButton, QLabel {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + ";margin: 0px"
            + ";spacing: 0px"
            + ";}"
            + """QToolButton::menu-indicator, QToolButton::menu-button:hover {
                    margin: 0px;
                    spacing: 0px;
                    image: none;
                    subcontrol-origin: border;
                    subcontrol-position: center top;
                }"""
        )
        StyleSheet_Widget = (
            """QToolButton, QLabel, RibbonToolButton, QLayout {
                        margin: 0px;
                        spacing: 0px;"""
                    + """;background: """
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + """;}"""
        )
        CommandButton.setStyleSheet(StyleSheet)
        ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow + StyleSheet)
        Label_Text.setStyleSheet(StyleSheet)
        btn.setStyleSheet(StyleSheet_Widget)

        # Set the correct dimensions
        btn.setFixedWidth(ButtonSize.width() + MenuButtonSpace + TextWidth)
        if showText is False:
            Label_Text.setHidden(True)
            btn.setFixedWidth(ButtonSize.width() + MenuButtonSpace)
        btn.setFixedHeight(ButtonSize.height())
        
        self.labelWidth = TextWidth
        self.menuButtonWidth = ArrowButton.width()

        return btn

    def CustomOptionMenu(Menu=None, actionList=None, parent=None):
        # If menu is none, define a new one
        if Menu is None:
            Menu = QMenu()
        # add all the actions from the action list
        for i in range(len(actionList)):
            action = actionList[i]
            if isinstance(action, QAction):
                Menu.addAction(action)
            if isinstance(action, list):
                # if it is a submenu, it is a list with two items
                # The first, is the default action with text
                # The second is the action with all the subactions, but without text or icon

                # Get the first action
                action_0 = action[0]
                # Get the second action
                action_1 = action[1]
                # Set the text and icon for the second action with those from the first action
                action_1.setText(action_0.text())
                action_1.setIcon(action_0.icon())
                # Set the objectName with the data from the first action to the second action. Needed for dragdrop
                action_1.setObjectName(action_0.data())
                # Add the second action
                Menu.addAction(action_1)
                

        # Set the stylesheet
        BackGroundColor = StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
        Menu.setStyleSheet("background-color: " + BackGroundColor + ";border: none;")

        # Define an custom enter event, to set "MenuEntered" to True on the ribbon and unfold the ribbon
        def enterEventCustom(event):
            if parent is not None:
                # Set the value in the parent for detecting that the menu is entered.
                # Needed for keeping the ribbon open while showing a dropdown menu
                parent.MenuEntered = True
                parent.UnfoldRibbon()

        Menu.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)

        # Set MenuEntered to True. This keeps the ribbon visible
        def on_OptionButton_clicked():
            parent.MenuEntered = True

        Menu.aboutToShow.connect(on_OptionButton_clicked)

        # Set MenuEntered to False. This allows the ribbon to fold after leaving the menu and the ribbon.
        def SetToFoldRibbon():
            if parent is not None:
                # If the menu is hidden, set the value in the parent for detecting that the menu is entered to False.
                parent.MenuEntered = False
                pos = QCursor.pos()
                if parent.geometry().contains(pos) is False:
                    parent.FoldRibbon()

        Menu.aboutToHide.connect(SetToFoldRibbon)
        return Menu

    def EmptyButton():
        btn = QToolButton()
        btn.mouseMoveEvent = lambda mouseEvent: CustomControls.mouseMoveEvent(
            btn, mouseEvent
        )
        return btn

class QuickAccessToolButton(QToolButton):
    def __init__(
        self,
        Action: QAction,
        Size: int = 0,
        Menu = None,
        MenuButtonSpace=0,
        parent=None,
        *args,
        **kwargs       
    ):
        QToolButton.__init__(self, parent=None, *args, **kwargs)
        self.menu = Menu
        self.menuButtonWidth = 0
        self.action = Action
        
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
                
        # Added the widget
        widget = self.CreateButton(Action,Size, Menu, MenuButtonSpace, parent)
        self.setFixedSize(QSize(Size + MenuButtonSpace, Size))
        self.layout.addWidget(widget)
        self.setContentsMargins(0,0,0,0)
        self.layout.setStretchFactor(widget, Size)

        StyleSheet_Widget = (
            """QToolButton, QLabel, RibbonToolButton, QLayout {
                        margin: 0px;
                        spacing: 0px;"""
                    + """;padding-right: """
                    + str(MenuButtonSpace) + """px"""
                    + """;background: """
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + """;border: none"""
                    + """;}"""
                    + """ QToolTip {
                    background-color: #FFFFE1;
                    color: black;
                    border: black solid 1px;
                    border-radius: 2px;
                    }"""
        )
        self.setStyleSheet(StyleSheet_Widget)
        
    def CreateButton(
        self,
        Action: QAction,
        Size: int = 0,
        Menu = None,
        MenuButtonSpace=0,
        parent=None,
    ):
        widget = QToolButton()
        CommandButton = QToolButton()
        ArrowButton = QToolButton()
        
        if type(Action) is QAction:
            CommandButton.setDefaultAction(Action)
        else:
            CommandButton.setDefaultAction(Action[0])
        
        CommandButton.setObjectName("CommandButton")
        ArrowButton.setObjectName("MenuButton")
        CommandButton.setIcon(CommandButton.defaultAction().icon())
        CommandButton.setIconSize(QSize(Size, Size).expandedTo(CommandButton.size()))
        CommandButton.setContentsMargins(0, 0, 0, 0)
        
        # Add the command button
        Layout = QGridLayout(widget)
        Layout.addWidget(CommandButton, 0,0)
        # Set the content margins to zero
        Layout.setContentsMargins(0, 0, 0, 0)
        Layout.setSpacing(0)
        
        if Menu is not None and len(Menu.actions()) > 1:
            # Define a menu
            ArrowButton.setMenu(Menu)
            Menu.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            StyleSheet_Menu = (
                "QMenu::item, QMenu::menuAction, QMenuBar::item, QMenu>QLabel {font-size: "
                + str(Parameters.FONTSIZE_MENUS)
                + "px;}"
            )
            Menu.setStyleSheet(StyleSheet_Menu)
            ArrowButton.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            # Set the height according the space for the menubutton
            ArrowButton.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
            ArrowButton.adjustSize()
            # Set the arrow to none. It will be defined via CSS
            ArrowButton.setArrowType(Qt.ArrowType.DownArrow)
            # Set the content margins
            ArrowButton.setContentsMargins(0, 0, 0, 0)            
            if MenuButtonSpace < 12:
                MenuButtonSpace = 12
            ArrowButton.setFixedWidth(MenuButtonSpace)
            # Add the Arrow button to the layout
            Layout.addWidget(ArrowButton,0,1)
        else:
            MenuButtonSpace = 0
        
        # Set the stylesheet for the controls
        StyleSheet = StyleMapping_Ribbon.ReturnStyleSheet(control="toolbutton")
        StyleSheet_Addition_Arrow = (
            str(StyleMapping_Ribbon.ReturnStyleSheet(control="toolbutton")) +
            "QToolButton, QLabel {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + ";margin: 0px"
            + ";spacing: 0px"
            + ";}"
            + """QToolButton::menu-indicator {
                    image: none;
                    subcontrol-origin: border;
                    subcontrol-position: center top;
                }"""
        )
        StyleSheet_Widget = (
            """QToolButton, QLabel, RibbonToolButton, QLayout {
                        margin: 0px;
                        spacing: 0px;"""
                    + """;background: """
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + """;border: none"""
                    + """;}"""
        )
        CommandButton.setStyleSheet(StyleSheet)
        ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow)
        widget.setStyleSheet(StyleSheet_Widget)

        # Set the correct dimensions
        CommandButton.setFixedSize(QSize(Size, Size))
        # ArrowButton.setFixedSize(QSize(MenuButtonSpace, Size))        
                
        return(widget)
                
    # Add dragdrop functionality
    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.MouseButton.LeftButton:
            try:
                drag = QDrag(self)
                mime = QMimeData()
                drag.setMimeData(mime)
                pixmap = QPixmap(self.size())
                self.render(pixmap)
                drag.setPixmap(pixmap)

                drag.exec_(Qt.DropAction.MoveAction)
            except Exception as e:
                print(e)

class CustomSeparator(RibbonSeparator):
    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.MouseButton.LeftButton:
            try:
                drag = QDrag(self)
                mime = QMimeData()
                drag.setMimeData(mime)
                pixmap = QPixmap(self.size())
                self.render(pixmap)
                drag.setPixmap(pixmap)

                if drag is not None:
                    drag.exec_(Qt.DropAction.MoveAction)
            except Exception as e:
                print(e)

class DragTargetIndicator(QLabel):
    _topMargins: int = 6
    _bottomMargins: int = 6
    _leftMargins: int = 6
    _rightMargins: int = 6
    _orientation: str = "right"
    
    def __init__(self, parent=None, orientation = None, margins = 6):
        """Create a new drag indicator

        Args:
            parent (optional): parent of the drag indicator. Defaults to None.
            orientation ("left", "right, "top", "bottom", optional): The orientation of the drag indicater. If set, a line is drawn otherwise a background color is set.  
            Defaults to None.
            margins (int, optional): the margins for the line if orientation is set. Defaults to 6.
        """        
        super().__init__(parent)
        self.setContentsMargins(0, 0, 0, 0)
        if orientation is None:
            self.setStyleSheet(
                StyleMapping_Ribbon.ReturnStyleSheet(
                    control="dragindicator",
                    HoverColor=Parameters.COLOR_BACKGROUND_HOVER,
                )
            )
        self._orientation = orientation
        self._topMargins = margins
        self._bottomMargins = margins
        self._leftMargins = margins
        self._rightMargins = margins
        self.setAcceptDrops(True)
    
    def paintEvent(self, event: QPaintEvent) -> None:
        if self._orientation is None:
            return
        painter = QPainter(self)
        pen = QPen()
        pen.setColor(QColor(Qt.GlobalColor.red))
        pen.setWidth(3)
        painter.setPen(pen)
        if self._orientation == "right":
            x1 = self.rect().x() + self.rect().width() -3
            painter.drawLine(
                QPoint(x1, self.rect().top() + self._topMargins),
                QPoint(x1, self.rect().bottom() - self._bottomMargins),
            )
        if self._orientation == "left":
            x1 = self.rect().x()
            painter.drawLine(
                QPoint(x1, self.rect().top() + self._topMargins),
                QPoint(x1, self.rect().bottom() - self._bottomMargins),
            )
        if self._orientation == "top":
            y1 = self.rect().y()
            painter.drawLine(
                QPoint(self.rect().left() + self._leftMargins, y1),
                QPoint(self.rect().right() - self._rightMargins, y1),
            )
        if self._orientation == "bottom":
            y1 = self.rect().y() - self.rect().heigth() +3
            painter.drawLine(
                QPoint(self.rect().left() + self._leftMargins, y1),
                QPoint(self.rect().right() - self._rightMargins, y1),
            )

class QuickAccessSeparator(QToolButton):
    _topMargins: int = 0
    _bottomMargins: int = 0
    
    def __init__(self, parent=None, margins = 2):
        """Create a new drag indicator

        Args:
            parent (optional): parent of the drag indicator. Defaults to None.
            orientation ("left", "right, "top", "bottom", optional): The orientation of the drag indicater. If set, a line is drawn otherwise a background color is set.  
            Defaults to None.
            margins (int, optional): the margins for the line if orientation is set. Defaults to 6.
        """        
        super().__init__(parent)
        self.setContentsMargins(0, 0, 0, 0)
        self._topMargins = margins
        self._bottomMargins = margins

    # Add dragdrop functionality
    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.MouseButton.LeftButton:
            try:
                drag = QDrag(self)
                mime = QMimeData()
                drag.setMimeData(mime)
                pixmap = QPixmap(self.size())
                self.render(pixmap)
                drag.setPixmap(pixmap)

                drag.exec_(Qt.DropAction.MoveAction)
            except Exception as e:
                print(e)
    
    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        pen = QPen()
        # pen.setColor(QColor(Qt.GlobalColor.red))
        pen.setColor(QColor(StyleMapping_Ribbon.ReturnStyleItem("FontColor")))
        pen.setWidth(0.5)
        painter.setPen(pen)

        x1 = (self.rect().x() + self.rect().width()) * 0.5
        painter.drawLine(
            QPoint(x1, self.rect().top() + self._topMargins),
            QPoint(x1, self.rect().bottom() - self._bottomMargins),
        )

class RightToolButton(QToolButton):
    
    def __init__(
        self,
        Menu: QMenu,
        Size: int = 0,
        MenuButtonSpace=0,
        parent=None,
        Icon = None,
        *args,
        **kwargs       
    ):
        QToolButton.__init__(self, parent=None, *args, **kwargs)
        self.menu = Menu
        self.menuButtonWidth = 0
        self.size = Size
        
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
                
        # Added the widget
        widget = self.CreateButton(Menu,Size, MenuButtonSpace, Icon, parent)
        self.setFixedSize(QSize(Size + MenuButtonSpace, Size))
        self.layout.addWidget(widget)
        self.setContentsMargins(0,0,0,0)
        self.layout.setStretchFactor(widget, Size)
        
        StyleSheet_Widget = (
            """QToolButton, QToolButton:hover {
                margin: 0px;
                spacing: 0px;"""
            + """;padding-right: """
            + str(MenuButtonSpace) + """px"""
            + """;background: """
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + """;border: none"""
            + """;}"""
            + """\n\nQToolTip {
            background-color: #FFFFE1;
            color: black;
            border: black solid 1px;
            border-radius: 2px;
            }"""
        )
        self.setStyleSheet(StyleSheet_Widget)
        
    def CreateButton(
        self,
        Menu: QMenu,
        Size: int = 0,
        MenuButtonSpace=0,
        Icon = None,
        parent=None,
    ):
        widget = QToolButton()
        CommandButton = QToolButton()
        ArrowButton = QToolButton()
        
        CommandButton.setObjectName("CommandButton")
        ArrowButton.setObjectName("MenuButton")
        self.actions = Menu.actions()
        if Icon is None:
            CommandButton.setIcon(self.actions[0].icon())
        else:
            CommandButton.setIcon(Icon)
        CommandButton.setIconSize(QSize(Size, Size).expandedTo(CommandButton.size()))
        CommandButton.setContentsMargins(0, 0, 0, 0)
        
        # Add the command button
        Layout = QGridLayout(widget)
        Layout.addWidget(CommandButton, 0,0)
        # Set the content margins to zero
        Layout.setContentsMargins(0, 0, 0, 0)
        Layout.setSpacing(0)
        
        # Define a menu
        ArrowButton.setMenu(Menu)
        Menu.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        StyleSheet_Menu = (
                "QMenu::item, QMenu::menuAction, QMenuBar::item, QMenu>QLabel {font-size: "
                + str(Parameters.FONTSIZE_MENUS)
                + """px;}"""
            )
        
        Menu.setStyleSheet(StyleSheet_Menu) 
        ArrowButton.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        # Set the height according the space for the menubutton
        ArrowButton.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        ArrowButton.adjustSize()
        # Set the arrow to none. It will be defined via CSS
        ArrowButton.setArrowType(Qt.ArrowType.DownArrow)
        # Set the content margins
        ArrowButton.setContentsMargins(0, 0, 0, 0)            
        if MenuButtonSpace < 12:
            MenuButtonSpace = 12
        ArrowButton.setFixedWidth(MenuButtonSpace)
        # Add the Arrow button to the layout
        Layout.addWidget(ArrowButton,0,1)

        # Peform a menu click when clicked on the label
        def mouseClickevent(event):
            ArrowButton.animateClick()

        CommandButton.mousePressEvent = lambda mouseClick: mouseClickevent(
            mouseClick
        )
        
        # Set the stylesheet for the controls
        StyleSheet = StyleMapping_Ribbon.ReturnStyleSheet(control="toolbutton")
        StyleSheet_Addition_Command = (
            "QToolButton, QToolButton:hover {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + ";margin: 0px"
            + ";spacing: 0px"
            + ";padding: 0px"
            + f";width: {Size}px"
            + ";}"
        )
        StyleSheet_Addition_Arrow = (
            "QToolButton, QToolButton:hover {background-color: "
            + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
            + ";margin: 0px"
            + ";spacing: 0px"
            + ";padding: 0px"
            + f";width: {MenuButtonSpace}px"
            + ";}"
            + """QToolButton::menu-indicator, QToolButton::menu-indicator:hover {
                    margin: 0px;
                    spacing: 0px;
                    padding: 0px;
                    image: none;
                    subcontrol-origin: border;
                    subcontrol-position: center top;                    
                }"""
        )
        StyleSheet_Widget = (
            """QToolButton, QToolButton:hover {
                        margin: 0px;
                        spacing: 0px;"""
                    + """;background: """
                    + StyleMapping_Ribbon.ReturnStyleItem("Background_Color")
                    + """;border: none"""
                    + ";}"
                    + """QToolButton::menu-indicator, QToolButton::menu-indicator:hover {
                    margin: 0px;
                    spacing: 0px;
                    padding: 0px;
                    image: none;
                    subcontrol-origin: border;
                    subcontrol-position: center top;                    
                }"""
        )
        CommandButton.setStyleSheet(StyleSheet_Addition_Command)
        ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow)
        widget.setStyleSheet(StyleSheet_Widget)
        
        def enterEventCustom(event):
            StyleSheet_Command = (
                """QToolButton, QToolButton:hover {
                    margin: 0px;
                    spacing: 0px;
                    padding: 0px;
                    border-top-left-radius: 2px;border-bottom-left-radius: 2px;
                    border-top-right-radius: 0px;border-bottom-right-radius: 0px;
                    ;background: """ + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                    + ";}"
                    + """QToolButton::menu-indicator {
                        margin: 0px;
                        spacing: 0px;
                        padding: 0px;
                        subcontrol-origin: border;
                        subcontrol-position: center top;
                        image: none;
                    }"""
            )
            StyleSheet_Arrow = (
                """QToolButton, QToolButton:hover {
                    margin: 0px;
                    spacing: 0px;
                    padding: 0px;
                    border-top-left-radius: 0px;border-bottom-left-radius: 0px;
                    border-top-right-radius: 2px;border-bottom-right-radius: 2px;
                    background: """ + StyleMapping_Ribbon.ReturnStyleItem("Background_Color_Hover")
                    + ";}"
                    + """QToolButton::menu-indicator {
                        margin: 0px;
                        spacing: 0px;
                        padding: 0px;
                        subcontrol-origin: border;
                        subcontrol-position: center top;
                        image: none;
                    }"""
            )
            CommandButton.setStyleSheet(StyleSheet_Command)
            ArrowButton.setStyleSheet(StyleSheet_Arrow)
            
        ArrowButton.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)
        CommandButton.enterEvent = lambda enterEvent: enterEventCustom(enterEvent)
        
        def leaveEventCustom(event):
            ArrowButton.setStyleSheet(StyleSheet_Addition_Arrow)
            CommandButton.setStyleSheet(StyleSheet)
            widget.setStyleSheet(StyleSheet_Widget)
            
        ArrowButton.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)
        CommandButton.leaveEvent = lambda leaveEvent: leaveEventCustom(leaveEvent)

        # Set the correct dimensions
        CommandButton.setFixedSize(QSize(Size, Size))  
                
        return(widget)
             
    # Add dragdrop functionality
    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.MouseButton.LeftButton:
            try:
                drag = QDrag(self)
                mime = QMimeData()
                drag.setMimeData(mime)
                pixmap = QPixmap(self.size())
                self.render(pixmap)
                drag.setPixmap(pixmap)

                drag.exec_(Qt.DropAction.MoveAction)
            except Exception as e:
                print(e)      
                
class Toggle(QCheckBox):

    _transparent_pen = QPen(Qt.transparent)
    _light_grey_pen = QPen(Qt.lightGray)

    def __init__(
        self,
        parent=None,
        bar_color=Qt.gray,
        checked_color="#00B0FF",
        handle_color=Qt.white,
    ):
        super().__init__(parent)

        # Save our properties on the object via self, so we can access them later
        # in the paintEvent.
        self._bar_brush = QBrush(bar_color)
        self._bar_checked_brush = QBrush(QColor(checked_color).lighter())

        self._handle_brush = QBrush(handle_color)
        self._handle_checked_brush = QBrush(QColor(checked_color))

        # Setup the rest of the widget.
        self.setContentsMargins(8, 0, 8, 0)
        self._handle_position = 0

        self.stateChanged.connect(self.handle_state_change)

    def sizeHint(self):
        return QSize(58, 45)

    def hitButton(self, pos: QPoint):
        return self.contentsRect().contains(pos)

    def paintEvent(self, e: QPaintEvent):

        contRect = self.contentsRect()
        handleRadius = round(0.24 * contRect.height())

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        p.setPen(self._transparent_pen)
        barRect = QRectF(
            0, 0, contRect.width() - handleRadius, 0.40 * contRect.height()
        )
        barRect.moveCenter(contRect.center())
        rounding = barRect.height() / 2

        # the handle will move along this line
        trailLength = contRect.width() - 2 * handleRadius
        xPos = contRect.x() + handleRadius + trailLength * self._handle_position

        if self.isChecked():
            p.setBrush(self._bar_checked_brush)
            p.drawRoundedRect(barRect, rounding, rounding)
            p.setBrush(self._handle_checked_brush)

        else:
            p.setBrush(self._bar_brush)
            p.drawRoundedRect(barRect, rounding, rounding)
            p.setPen(self._light_grey_pen)
            p.setBrush(self._handle_brush)

        p.drawEllipse(QPointF(xPos, barRect.center().y()), handleRadius, handleRadius)

        p.end()

    @Slot(int)
    def handle_state_change(self, value):
        self._handle_position = 1 if value else 0

    @Property(float)
    def handle_position(self):
        return self._handle_position

    @handle_position.setter
    def handle_position(self, pos):
        """change the property
        we need to trigger QWidget.update() method, either by:
            1- calling it here [ what we're doing ].
            2- connecting the QPropertyAnimation.valueChanged() signal to it.
        """
        self._handle_position = pos
        self.update()

    @Property(float)
    def pulse_radius(self):
        return self._pulse_radius

    @pulse_radius.setter
    def pulse_radius(self, pos):
        self._pulse_radius = pos
        self.update()

class AnimatedToggle(Toggle):

    _transparent_pen = QPen(Qt.GlobalColor.transparent)
    _light_grey_pen = QPen(Qt.GlobalColor.lightGray)

    def __init__(
        self,
        *args,
        pulse_unchecked_color="#44999999",
        pulse_checked_color="#4400B0EE",
        **kwargs
    ):

        self._pulse_radius = 0

        super().__init__(*args, **kwargs)

        self.animation = QPropertyAnimation(self, b"handle_position", self)
        self.animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self.animation.setDuration(200)  # time in ms

        self.pulse_anim = QPropertyAnimation(self, b"pulse_radius", self)
        self.pulse_anim.setDuration(350)  # time in ms
        self.pulse_anim.setStartValue(10)
        self.pulse_anim.setEndValue(20)

        self.animations_group = QSequentialAnimationGroup()
        self.animations_group.addAnimation(self.animation)
        self.animations_group.addAnimation(self.pulse_anim)

        self._pulse_unchecked_animation = QBrush(QColor(pulse_unchecked_color))
        self._pulse_checked_animation = QBrush(QColor(pulse_checked_color))

    @Slot(int)
    def handle_state_change(self, value):
        self.animations_group.stop()
        if value:
            self.animation.setEndValue(1)
        else:
            self.animation.setEndValue(0)
        self.animations_group.start()

    def paintEvent(self, e: QPaintEvent):

        contRect = self.contentsRect()
        handleRadius = round(0.24 * contRect.height())

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        p.setPen(self._transparent_pen)
        barRect = QRectF(
            0, 0, contRect.width() - handleRadius, 0.40 * contRect.height()
        )
        barRect.moveCenter(contRect.center())
        rounding = barRect.height() / 2

        # the handle will move along this line
        trailLength = contRect.width() - 2 * handleRadius

        xPos = contRect.x() + handleRadius + trailLength * self._handle_position

        if self.pulse_anim.state() == QPropertyAnimation.State.Running:
            p.setBrush(
                self._pulse_checked_animation
                if self.isChecked()
                else self._pulse_unchecked_animation
            )
            p.drawEllipse(
                QPointF(xPos, barRect.center().y()),
                self._pulse_radius,
                self._pulse_radius,
            )

        if self.isChecked():
            p.setBrush(self._bar_checked_brush)
            p.drawRoundedRect(barRect, rounding, rounding)
            p.setBrush(self._handle_checked_brush)

        else:
            p.setBrush(self._bar_brush)
            p.drawRoundedRect(barRect, rounding, rounding)
            p.setPen(self._light_grey_pen)
            p.setBrush(self._handle_brush)

        p.drawEllipse(QPointF(xPos, barRect.center().y()), handleRadius, handleRadius)

        p.end()

class ToggleAction(QWidgetAction):
    Toggle = Toggle()
        
    checkStateChanged = Toggle.stateChanged
    checkState = Toggle.checkState()
    focusPolicy = Toggle.focusPolicy()
    TextPostion = ""
    
    def __init__(self, parent, text, TextPostion = "Right", FontSize = 12):
        super().__init__(parent)
        layout_H = QHBoxLayout()
        layout_V = QVBoxLayout()
        self.widget = QWidget()
        self.TextPostion = TextPostion
        
        self.label = QLabel(text)
        Font = QFont()
        Font.setPixelSize(FontSize)
        self.label.setFont(Font)
        self.label.setFixedHeight(self.label.fontMetrics().height())
        
        # Text right from toggle
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout_H.addWidget(self.Toggle)
        layout_H.addWidget(self.label)
        layout_H.setSpacing(0)
        layout_H.setContentsMargins(3,0,3,0)

        # Text above checkbox
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout_V.addWidget(self.label)
        layout_V.addWidget(self.Toggle)
        layout_V.setSpacing(0)
        layout_V.setContentsMargins(3,0,3,0)

        if TextPostion == "Right":
            self.widget.setLayout(layout_H)
        if TextPostion == "Top":
            self.widget.setLayout(layout_V)
    
        self.setCheckable(True)
        self.setDefaultWidget(self.widget)
        return
        
    def setCheckState(self, CheckState: Qt.CheckState):
        self.Toggle.setCheckState(CheckState)
        if CheckState == Qt.CheckState.Checked:
            self.checkState = Qt.CheckState.Checked
            self.Toggle._handle_position = 1
            self.Toggle.update()
        else:
            self.checkState = Qt.CheckState.Unchecked
            self.Toggle._handle_position = 0
            self.Toggle.update()
        return

    def setChecked(self, arg_1, /):
        self.Toggle.setChecked(arg_1)
        if arg_1 is True:
            self.Toggle._handle_position = 1
            self.Toggle.update()
        else:
            self.Toggle._handle_position = 0
            self.Toggle.update()
        return

    def isChecked(self, /) -> bool:
        return self.Toggle.isChecked()
    
    def setFixedSize(self, w, h):
        self.Toggle.setFixedSize(w, h)
        if self.TextPostion == "Right":
            height = max(self.Toggle.height(), self.label.height())
            self.widget.setFixedHeight(height+3)
        if self.TextPostion == "Top":
            self.widget.setFixedHeight(self.Toggle.height() + self.label.height() + 3)
        return
    
    def setFocusPolicy(self, policy: Qt.FocusPolicy):
        self.setFocusPolicy(policy)
        self.focusPolicy = policy
        return
    
    def setObjectName(self, objectName = ""):
        self.Toggle.setObjectName(objectName)
        
    def styleSheet(self):
        return self.PlainTextEdit.styleSheet()
    
    def setStyleSheet(self, styleSheet):
        self.Toggle.setStyleSheet(styleSheet)
        self.label.setStyleSheet(styleSheet)
        self.widget.setStyleSheet(styleSheet)
 
class CheckBoxAction(QWidgetAction):
    checkbox = QCheckBox()        
    checkStateChanged = checkbox.stateChanged

    def __init__(self, parent, text, TextPostion = "Right", FontSize = 12):
        super().__init__(parent)
        layout_H = QHBoxLayout()
        layout_V = QVBoxLayout()
        self.widget = QWidget()
        self.label = QLabel(text)
        Font = QFont()
        Font.setPixelSize(FontSize)
        self.label.setFont(Font)
        self.label.setFixedHeight(self.label.fontMetrics().height())
        
        # Connect a clickevent with the toggle
        def MouseClickEvent(checkbox: QCheckBox):
            checkbox.toggle()
            return
        
        self.label.mouseReleaseEvent = lambda e, x=self.checkbox: MouseClickEvent(x)
        
        # Text right from checkbox
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout_H.addWidget(self.checkbox)
        layout_H.addWidget(self.label)
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout_H.addWidget(spacer)
        layout_H.setContentsMargins(3,0,3,0)
        
        # Text above checkbox
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout_V.addWidget(self.label)
        layout_V.addWidget(self.checkbox)
        layout_V.setContentsMargins(3,0,3,0)
        
        if TextPostion == "Right":
            self.widget.setLayout(layout_H)
        if TextPostion == "Top":
            self.widget.setLayout(layout_V)
            
        self.setCheckable(True)
        self.setDefaultWidget(self.widget)
        return

    def setCheckState(self, CheckState: Qt.CheckState):
        self.checkbox.setCheckState(CheckState)
        return

    def setChecked(self, arg_1, /):
        self.checkbox.setChecked(arg_1)
        return    

    def isChecked(self, /) -> bool:
        return self.checkbox.isChecked()
    
    def setFixedWidth(self, w):
        self.checkbox.setFixedWidth(w)
        return
    
    def setFixedHeight(self, h):
        self.checkbox.setFixedHeight(h)
        return
    
    def setFixedSize(self, w, h):
        self.checkbox.setFixedSize(w, h)
        return
    
    def setObjectName(self, objectName = ""):
        self.checkbox.setObjectName(objectName)
        
    def styleSheet(self):
        return self.checkbox.styleSheet()
    
    def setStyleSheet(self, styleSheet):
        self.checkbox.setStyleSheet(styleSheet)
        self.label.setStyleSheet(styleSheet)
        self.widget.setStyleSheet(styleSheet)
        return

class SpinBoxAction(QWidgetAction):
        
    spinbox = QSpinBox()
    spinbox.setAlignment(Qt.AlignmentFlag.AlignCenter)
    
    valueChanged =  spinbox.valueChanged
    
    def __init__(self, parent, text, TextPostion = "Right", FontSize = 12):
        super().__init__(parent)
        layout_H = QHBoxLayout()
        layout_V = QVBoxLayout()
        self.widget = QWidget()
        self.label = QLabel(text)
        Font = QFont()
        Font.setPixelSize(FontSize)
        self.label.setFont(Font)
        self.label.setFixedHeight(self.label.fontMetrics().height())
        
        # Text right from spinbox
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout_H.addWidget(self.spinbox)
        layout_H.addWidget(self.label)
        self.widget.setLayout(layout_H)
        
        # Text above spinbox
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout_V.addWidget(self.label)
        layout_V.addWidget(self.spinbox)
        
        if TextPostion == "Right":
            self.widget.setLayout(layout_H)
        if TextPostion == "Top":
            self.widget.setLayout(layout_V)

        self.setDefaultWidget(self.widget)
        return
        
    def value(self, /):
        return self.spinbox.value()
    
    def setMaximum(self, max: int, /):
        self.spinbox.setMaximum(max)
        return
    
    def setMinimum(self, min: int, /):
        self.spinbox.setMinimum(min)
        return
    
    def setValue(self, val, /):
        self.spinbox.setValue(val)
        return
    
    def setFixedWidth(self, w):
        self.spinbox.setFixedWidth(w)
        return
    
    def setFixedHeight(self, h):
        self.spinbox.setFixedHeight(h)
        return
    
    def setFixedSize(self, w, h):
        self.spinbox.setFixedSize(w, h)
        return
    
    def setObjectName(self, objectName = ""):
        self.spinbox.setObjectName(objectName)
    
class ComboBoxAction(QWidgetAction):
    combobox = QComboBox()
    combobox.setStyleSheet("""QComboBox {padding-left: 6px;}""")
            
    confirmButton = QToolButton()
    # This works not with PySide2
    try:
        confirmButton.setShortcut(Qt.Key.Key_Enter)
    except Exception:
        pass

    activated = combobox.activated
    currentTextChanged = combobox.currentTextChanged
    currentIndexChanged = combobox.currentIndexChanged
    editTextChanged = combobox.editTextChanged
    
    clicked = confirmButton.clicked
    
    TextPostion = ""
    
    def __init__(self, parent, text, TextPostion = "Right", FontSize = 12, EnableConfirmButton = False, ButtonText = "Add"):
        super().__init__(parent)
        self.TextPostion = TextPostion
        self.combobox.setFixedHeight(24)
        self.combobox.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
                
        self.confirmButton.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.confirmButton.setText(ButtonText)
        Font = QFont()
        Font.setPixelSize(FontSize)
        self.confirmButton.setFont(Font)
        self.confirmButton.setVisible(EnableConfirmButton)
        self.confirmButton.setFixedHeight(24)
        self.confirmButton.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Preferred)

        layout_combobox = QHBoxLayout()
        layout_h = QHBoxLayout()
        layout_v = QVBoxLayout()
        layout = None
        self.widget = QWidget()
        self.label = QLabel()
        
        self.label.setText(text)
        Font = QFont()
        Font.setPixelSize(FontSize)
        self.label.setFont(Font)
        self.label.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        self.label.setFixedHeight(self.label.fontMetrics().height()+12)
        self.combobox.setFont(Font)
        
        # Make the text position accesible for the functions
        self.TextPosition = TextPostion
        
        layout_combobox.addWidget(self.combobox)
        layout_combobox.addWidget(self.confirmButton)
        
        # Text right from combobox
        if TextPostion == "Right":            
            layout_h.addLayout(layout_combobox)
            layout_h.addWidget(self.label)
            
            # Adjust the size of the label to the widget
            self.widget.setFixedHeight(max(self.combobox.height(), self.label.height()))            
            layout = layout_h
                    
         # Text above checkbox
        if TextPostion == "Top":
            layout_v.addWidget(self.label)
            layout_v.addLayout(layout_combobox)
   
            # Adjust the size of the label to the widget            
            self.widget.setFixedHeight(
                self.combobox.height() 
                + self.label.height() 
                + 16
                )
            layout = layout_v
        
        layout.setSpacing(0)
        layout.setContentsMargins(3,0,3,0)
        self.widget.setLayout(layout)

        self.setDefaultWidget(self.widget)
        return
    
    def setEditable(self, editable = False):
        self.combobox.setEditable(editable)
        if editable:
            self.combobox.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        else:
            self.combobox.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        return
    
    def clearEditText(self):
        self.combobox.clearEditText()
        return
    
    def addItem(self, text: str, /, userData: typing.Any = None) -> None:
        exists = False
        for i in range(self.combobox.count()):
            if self.combobox.itemText(i) == text:
                exists = True
                break
        if exists is False:
            self.combobox.addItem(text, userData)
        return
    
    def removeItem(self, text: str):
        for i in range(self.combobox.count()):
            if self.combobox.itemText(i) == text:
                self.combobox.removeItem(i)
                break
        return
    
    def currentText(self, /):
        return self.combobox.currentText()
    
    def setCurrentText(self, text: str, /):
        self.combobox.setCurrentText(text)
        return
    
    def itemText(self, index, /):
        return self.combobox.itemText(index)
    
    def count(self, /):
        return self.combobox.count()
    
    def setFixedWidth(self, w):
        self.widget.setFixedWidth(w)
        return
    
    def setFixedHeight(self, h):
        self.widget.setFixedHeight(h)
        self.label.adjustSize()
        
        if self.TextPosition == "Right":
            self.combobox.setFixedHeight(h)
            self.label.setFixedHeight(h)
            self.confirmButton.setFixedHeight(h)
        return
    
    def setFixedSize(self, w, h):
        self.widget.setFixedSize(w, h)
        self.confirmButton.setFixedHeight(h)
        if self.TextPostion == "Right":
            height = max(self.combobox.height(), self.label.height())
            self.widget.setFixedHeight(height + 3)
        if self.TextPostion == "Top":
            self.widget.setFixedHeight(self.combobox.height() + self.label.height())
        return
    
    def setObjectName(self, objectName = ""):
        self.combobox.setObjectName(objectName)
        
    def styleSheet(self):
        return self.combobox.styleSheet()
    
    def setStyleSheet(self, styleSheet):
        self.combobox.setStyleSheet(styleSheet)
        self.label.setStyleSheet(styleSheet)
        self.widget.setStyleSheet(styleSheet)
    
    def setSizePolicy(self, horizontal: QSizePolicy.Policy, vertical: QSizePolicy.Policy):
        self.combobox.setSizePolicy(horizontal, vertical)

    
class LineEditAction(QWidgetAction):
        
    lineEdit = QLineEdit()
    lineEdit.setFixedSize(300, 21)
    lineEdit.setClearButtonEnabled(True)
        
    editingFinished  = lineEdit.editingFinished    
    textChanged =  lineEdit.textChanged
    returnPressed = lineEdit.returnPressed
    
    def __init__(self, parent, text, FontSize = 12):
        super().__init__(parent)
        layout = QVBoxLayout()
        self.widget = QWidget()
        self.label = QLabel(text)
        self.label.setWordWrap(True)
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        Font = QFont()
        Font.setPixelSize(FontSize)
        self.label.setFont(Font)
        self.label.setFixedHeight(self.label.fontMetrics().height())
        
        layout.setContentsMargins(3,0,3,0)
        layout.addWidget(self.label)        
        layout.addWidget(self.lineEdit)
        self.widget.setLayout(layout)

        self.setDefaultWidget(self.widget)
        return
    
    def text(self):
        return self.lineEdit.text()

    def setText(self, val):
        self.lineEdit.setText(val)
        return
    
    def setPlaceholderText(self, val):
        self.lineEdit.setPlaceholderText(val)
        return
    
    def setFixedWidth(self, w):
        self.lineEdit.setFixedWidth(w)
        self.label.setFixedWidth(w)
        return
    
    def setFixedHeight(self, h):
        self.lineEdit.setFixedHeight(h)
        return
    
    def setFixedSize(self, w, h):
        self.lineEdit.setFixedSize(w,h)
        
    def setClearButtonEnabled(self, enable: bool):
        self.lineEdit.setClearButtonEnabled(enable)
        return
    
    def setObjectName(self, objectName = ""):
        self.lineEdit.setObjectName(objectName)
        
    def styleSheet_Text(self):
        return self.lineEdit.styleSheet()
    
    def setStyleSheet_Text(self, styleSheet):
        self.lineEdit.setStyleSheet(styleSheet)
        return
    
    def styleSheet(self):
        return self.widget.styleSheet()
    
    def setStyleSheet(self, styleSheet):
        self.label.setStyleSheet(styleSheet)
        self.widget.setStyleSheet(styleSheet)
        return

class PlainTextEditAction(QWidgetAction):
        
    PlainTextEdit = QPlainTextEdit()
    PlainTextEdit.setFixedSize(300, 21)
    PlainTextEdit.setMaximumBlockCount(2)
    margins = PlainTextEdit.contentsMargins()
          
    textChanged =  PlainTextEdit.textChanged
    
    def __init__(self, parent, text, FontSize = 12):
        super().__init__(parent)
        layout = QVBoxLayout()
        self.widget = QWidget()
        self.label = QLabel(text)
        self.label.setWordWrap(True)
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        Font = QFont()
        Font.setPixelSize(FontSize)
        self.label.setFont(Font)
        self.label.setFixedHeight(self.label.fontMetrics().height())
        
        # layout.setSpacing(0)
        layout.setContentsMargins(3,0,3,0)
        layout.addWidget(self.label)        
        layout.addWidget(self.PlainTextEdit)
        self.widget.setLayout(layout)

        self.setDefaultWidget(self.widget)
        
        return
    
    def setLineWrapMode(self, mode: QPlainTextEdit.LineWrapMode):
        self.PlainTextEdit.setWordWrapMode(mode)
        return
    
    def setWordWrapMode(self, policy: QTextOption.WrapMode):
        self.PlainTextEdit.setWordWrapMode(policy)
        return
    
    def setVerticalScrollBarPolicy(self, arg_1: Qt.ScrollBarPolicy):
        self.PlainTextEdit.setVerticalScrollBarPolicy(arg_1)
        return
    
    def setHorizontalScrollBarPolicy(self, arg_1: Qt.ScrollBarPolicy):
        self.PlainTextEdit.setHorizontalScrollBarPolicy(arg_1)
        return
    
    def text(self):
        return self.PlainTextEdit.toPlainText()

    def setText(self, val):
        self.PlainTextEdit.setPlainText(val)
        return
    
    def setPlaceholderText(self, val):
        self.PlainTextEdit.setPlaceholderText(val)
        return
    
    def setFixedWidth(self, w):
        self.PlainTextEdit.setFixedWidth(w)
        self.label.setFixedWidth(w)
        return
    
    def setFixedHeight(self, h):
        self.PlainTextEdit.setFixedHeight(h)
        self.widget.setFixedHeight(self.PlainTextEdit.height() + self.label.height() + 3)
        return
    
    def setFixedSize(self, w, h):
        self.PlainTextEdit.setFixedSize(w, h)
        self.widget.setFixedHeight(self.PlainTextEdit.height() + self.label.height() + 3)
        return
    
    def setFixedSize(self, w, h):
        self.PlainTextEdit.setFixedSize(w,h)
    
    def setObjectName(self, objectName = ""):
        self.PlainTextEdit.setObjectName(objectName)   
        return
    
    def styleSheet_Text(self):
        return self.PlainTextEdit.styleSheet()
    
    def setStyleSheet_Text(self, styleSheet):
        self.PlainTextEdit.setStyleSheet(styleSheet)
        return
    
    def styleSheet(self):
        return self.widget.styleSheet()
    
    def setStyleSheet(self, styleSheet):
        self.label.setStyleSheet(styleSheet)
        self.widget.setStyleSheet(styleSheet)
        return
 
class ButtonAction(QWidgetAction):
        
    ToolButton = QToolButton()
        
    clicked  = ToolButton.clicked
    triggerd = ToolButton.triggered   
    
    def __init__(self, parent, text, FontSize = 12, TextAlignment = Qt.AlignmentFlag.AlignLeft):
        super().__init__(parent)
        layout = QHBoxLayout()
        self.label = QLabel()
        # Determine the number of lines in the text and set the text accordingly        
        rowList = StandardFunctions.ReturnWrappedText(text=text, max_Lines=2, returnList=True)
        if len(rowList) == 1:
            self.label = QLabel(rowList[0])
        if len(rowList) > 1:
            text = rowList[0] + "\n" + rowList[1]
            self.label.setText(text)
        self.label.setWordWrap(True)
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        Font = QFont()
        Font.setPixelSize(FontSize)
        self.label.setFont(Font)

        # Add the label to the layout
        layout.addWidget(self.label) 
        # Adjust the spacing and margins       
        layout.setSpacing(0)
        layout.setContentsMargins(6,0,6,0)
        # Add the layout to the widget
        self.ToolButton.setLayout(layout)
        # Adjust the size of the label to the widget
        self.label.adjustSize()
        # Set a fixed heigth
        self.ToolButton.setFixedHeight(self.label.height() + 6)

        self.setDefaultWidget(self.ToolButton)
        return
    
    def text(self):
        return self.label.text()

    def setText(self, val):
        self.label.setText(val)
        return
    
    def setFixedWidth(self, w):
        self.ToolButton.setFixedWidth(w)
        return
    
    def setFixedHeight(self, h):
        self.ToolButton.setFixedHeight(h)
        self.label.setFixedHeight(h-6)
        return

    def setObjectName(self, objectName = ""):
        self.ToolButton.setObjectName(objectName)
        return
    
    def styleSheet(self):
        return self.ToolButton.styleSheet()
    
    def setStyleSheet(self, styleSheet):
        self.ToolButton.setStyleSheet(styleSheet)
        self.label.setStyleSheet(styleSheet)
    
class StayOpenMenu(QMenu):
    """A menu that stays open until the user clicks outside of it
    or chooses an actionable item.

    Based on https://gist.github.com/mpaperno/cd65ebf255945a6c1272fdf9e3c0746c
    
    https://gist.github.com/mpaperno/cd65ebf255945a6c1272fdf9e3c0746c
    """

    _about_to_hide: bool

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._about_to_hide = False

        self.aboutToHide.connect(self.on_about_to_hide)
        self.aboutToShow.connect(self.on_about_to_show)

        self.installEventFilter(self)

    def on_about_to_hide(self):
        self._about_to_hide = True

    def on_about_to_show(self):
        self._about_to_hide = False

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:  # type: ignore

        while True:
            if obj is not self:
                break
            if self._about_to_hide:
                break

            active_ac = self.activeAction()
            if not active_ac:
                break
            if not active_ac.isEnabled():
                break
            if active_ac.isSeparator():
                break
            if active_ac.menu():
                break
            if not active_ac.isCheckable():
                break

            style = QApplication.style()
            assert style is not None

            if event.type() == QEvent.Type.KeyPress:
                key = cast("QKeyEvent", event).key()
                if not (
                    key == Qt.Key.Key_Return
                    or key == Qt.Key.Key_Enter
                    or (
                        key == Qt.Key.Key_Space
                        and style.styleHint(
                            QStyle.StyleHint.SH_Menu_SpaceActivatesItem,
                            None,
                            self
                        )
                    )
                ):
                    break
            elif event.type() != QEvent.Type.MouseButtonRelease:
                break

            active_ac.trigger()
            event.accept()
            return True

        return super().eventFilter(obj, event)