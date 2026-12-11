from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTreeWidget, QTreeWidgetItem, QPushButton

class ScenePanel(QWidget):
    layer_selected = Signal(str)
    visibility_changed = Signal(str, bool)
    remove_requested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setMinimumWidth(210)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("SCENE"))
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Layer", "Points"])
        self.tree.itemSelectionChanged.connect(self._selection_changed)
        self.tree.itemChanged.connect(self._item_changed)
        layout.addWidget(self.tree)
        remove = QPushButton("Remove selected")
        remove.clicked.connect(self._remove_selected)
        layout.addWidget(remove)

    def add_layer(self, layer):
        item = QTreeWidgetItem([layer.name, f"{len(layer.cloud.points):,}"])
        item.setData(0, Qt.UserRole, layer.id)
        item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
        item.setCheckState(0, Qt.Checked)
        self.tree.addTopLevelItem(item)

    def select_layer(self, layer_id):
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            if item.data(0, Qt.UserRole) == layer_id:
                self.tree.setCurrentItem(item)
                break

    def remove_layer(self, layer_id):
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            if item.data(0, Qt.UserRole) == layer_id:
                self.tree.takeTopLevelItem(i)
                break

    def _selection_changed(self):
        items = self.tree.selectedItems()
        if items:
            self.layer_selected.emit(items[0].data(0, Qt.UserRole))

    def _item_changed(self, item, column):
        if column == 0:
            self.visibility_changed.emit(
                item.data(0, Qt.UserRole), item.checkState(0) == Qt.Checked
            )

    def _remove_selected(self):
        items = self.tree.selectedItems()
        if items:
            self.remove_requested.emit(items[0].data(0, Qt.UserRole))
