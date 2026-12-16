package fashionv6;

import com.vp.plugin.*;
import com.vp.plugin.model.*;
import com.vp.plugin.model.factory.IModelElementFactory;
import com.vp.plugin.diagram.*;
import com.vp.plugin.diagram.connector.*;
import com.vp.plugin.diagram.shape.*;
import java.awt.Color;
import java.awt.Point;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.swing.Timer;

/**
 * Atelier Fashion V6 Visual Paradigm Plugin.
 * Builds native editable UML Class Diagrams, Layered Architecture Diagrams,
 * and native Entity Relationship Diagrams (ERD) with exact geometry,
 * orthogonal routing, line jumps, and two-pass native size measurement.
 */
public class FashionV6Plugin implements VPPlugin {
  static final Path ROOT = Paths.get("D:/PROJECTS/ISA-D/tieuluan");
  static final Path WORK = ROOT.resolve("automation/vp-v6-work");
  Path currentExportDir = ROOT.resolve("diagrams/v6");
  Timer timer;
  boolean busy = false;

  @Override
  public void loaded(VPPluginInfo info) {
    try {
      Files.createDirectories(WORK);
      Files.write(WORK.resolve("plugin-loaded.txt"),
          Collections.singletonList("Loaded FashionV6Plugin " + new Date()),
          StandardCharsets.UTF_8);
    } catch (Exception ignored) {}

    timer = new Timer(800, e -> {
      if (busy) return;
      Path job = WORK.resolve("job.tsv");
      if (Files.exists(job)) {
        busy = true;
        try {
          List<String> lines = Files.readAllLines(job, StandardCharsets.UTF_8);
          Files.deleteIfExists(job);
          runJob(lines);
        } catch (Throwable ex) {
          writeError(ex);
          busy = false;
        }
      }
    });
    timer.start();
  }

  @Override
  public void unloaded() {
    if (timer != null) timer.stop();
  }

  void writeError(Throwable ex) {
    try (PrintWriter out = new PrintWriter(
        new OutputStreamWriter(new FileOutputStream(WORK.resolve("error.txt").toFile()), StandardCharsets.UTF_8))) {
      ex.printStackTrace(out);
    } catch (Exception ignored) {}
  }

  void writeDone(String msg) throws IOException {
    Files.deleteIfExists(WORK.resolve("error.txt"));
    Files.write(WORK.resolve("done.txt"),
        Collections.singletonList(msg + " " + new Date()),
        StandardCharsets.UTF_8);
  }

  String unesc(String s) {
    return s == null ? "" : s.replace("\\n", "\n").replace("\\t", "\t");
  }

  Color parseColor(String hex) {
    if (hex == null || hex.trim().isEmpty()) return null;
    String h = hex.trim();
    if (!h.startsWith("#")) h = "#" + h;
    return Color.decode(h);
  }

  void applyFill(IShapeUIModel shape, String hex) {
    Color c = parseColor(hex);
    if (c != null && shape != null && shape.getFillColor() != null) {
      shape.getFillColor().setColor1(c, true);
      shape.getFillColor().setColor2(c, true);
    }
  }

  Point[] parsePoints(String spec) {
    if (spec == null || spec.trim().isEmpty()) return null;
    String[] ps = spec.trim().split(";");
    Point[] pts = new Point[ps.length];
    for (int i = 0; i < ps.length; i++) {
      String[] xy = ps[i].split(",");
      pts[i] = new Point(Integer.parseInt(xy[0].trim()), Integer.parseInt(xy[1].trim()));
    }
    return pts;
  }

  String mapVisibility(String vis) {
    if (vis == null) return IAttribute.VISIBILITY_PRIVATE;
    switch (vis.trim()) {
      case "+": case "public": return IAttribute.VISIBILITY_PUBLIC;
      case "#": case "protected": return IAttribute.VISIBILITY_PROTECTED;
      case "~": case "package": return IAttribute.VISIBILITY_PACKAGE;
      default: return IAttribute.VISIBILITY_PRIVATE;
    }
  }

  void configureDiagramOrthogonal(IDiagramUIModel d) {
    d.setConnectorStyle(IConnectorUIModel.CS_RECTI_LINEAR);
    d.setConnectorLineJumps(IConnectorUIModel.CLJ_ARC);
    d.setConnectorLabelOrientation(IConnectorUIModel.CLO_HORIZONTAL_ONLY);
    d.setAutoFitShapesSize(false);
    d.setGridVisible(false);
  }

  void deleteExistingDiagramAndPackage(IProject project, String diagramTitle, String pkgName) {
    for (IDiagramUIModel old : project.toDiagramArray()) {
      if (diagramTitle.equals(old.getName())) {
        old.delete();
      }
    }
    if (pkgName != null && !pkgName.isEmpty()) {
      List<IModelElement> toDelete = new ArrayList<>();
      for (IModelElement el : project.toModelElementArray()) {
        if (pkgName.equals(el.getName()) &&
            (el instanceof IPackage || el instanceof IModel)) {
          toDelete.add(el);
        }
      }
      for (IModelElement el : toDelete) {
        try { el.delete(); } catch (Exception ignored) {}
      }
    }
  }

  void runJob(List<String> lines) throws Exception {
    if (lines.isEmpty()) {
      writeDone("EMPTY");
      busy = false;
      return;
    }
    String[] header = lines.get(0).split("\t", -1);
    header[0] = header[0].replace("\uFEFF", "");
    ApplicationManager app = ApplicationManager.instance();
    ProjectManager pm = app.getProjectManager();

    switch (header[0]) {
      case "OPEN": {
        File f = new File(header[1]);
        if (!pm.openProject(f)) {
          throw new IOException("Could not open project: " + f);
        }
        writeDone("OPEN " + f.getName());
        busy = false;
        return;
      }
      case "NEWPROJECT": {
        pm.newProject();
        if (header.length > 1 && !header[1].isEmpty()) {
          pm.getProject().setName(header[1]);
        }
        if (header.length > 2 && !header[2].isEmpty()) {
          pm.saveProjectAs(new File(header[2]));
        }
        writeDone("NEWPROJECT");
        busy = false;
        return;
      }
      case "SAVE": {
        if (header.length > 1 && !header[1].isEmpty()) {
          pm.saveProjectAs(new File(header[1]));
        } else {
          pm.saveProject();
        }
        writeDone("SAVE");
        busy = false;
        return;
      }
      case "SET_EXPORT_DIR": {
        currentExportDir = Paths.get(header[1]);
        Files.createDirectories(currentExportDir);
        writeDone("SET_EXPORT_DIR " + currentExportDir);
        busy = false;
        return;
      }
      case "BUILD_UML": {
        buildUmlDiagram(lines, header);
        return;
      }
      case "BUILD_CLASS": {
        buildClassDiagram(lines, header);
        return; // busy reset inside finish timer
      }
      case "BUILD_ERD": {
        buildErdDiagram(lines, header);
        return; // busy reset inside finish timer
      }
      case "AUDIT": {
        runAudit(header.length > 1 ? header[1] : WORK.resolve("audit.tsv").toString());
        writeDone("AUDIT");
        busy = false;
        return;
      }
      case "DELETE_DIAGRAM": {
        deleteExistingDiagramAndPackage(pm.getProject(), header[1], header.length > 2 ? header[2] : "");
        if (header.length > 3 && !header[3].isEmpty()) {
          pm.saveProjectAs(new File(header[3]));
        } else {
          pm.saveProject();
        }
        writeDone("DELETE_DIAGRAM " + header[1]);
        busy = false;
        return;
      }
      default:
        throw new IllegalArgumentException("Unknown command: " + header[0]);
    }
  }

  void buildClassDiagram(List<String> lines, String[] header) throws Exception {
    // header: BUILD_CLASS \t exportBase \t diagramTitle \t modelPkgName \t saveVppPath \t measureOnly(0|1) \t showTypes(0|1)
    String exportBase = header[1];
    String diagramTitle = header[2];
    String modelPkgName = header[3];
    String saveVppPath = header.length > 4 ? header[4] : "";
    boolean measureOnly = header.length > 5 && "1".equals(header[5]);
    boolean showTypes = header.length <= 6 || !"0".equals(header[6]);

    ApplicationManager app = ApplicationManager.instance();
    IProject project = app.getProjectManager().getProject();
    DiagramManager dm = app.getDiagramManager();
    IModelElementFactory factory = IModelElementFactory.instance();

    deleteExistingDiagramAndPackage(project, diagramTitle, modelPkgName);

    IPackage rootPkg = factory.createPackage();
    rootPkg.setName(modelPkgName);

    IDiagramUIModel d = dm.createDiagram(DiagramManager.DIAGRAM_TYPE_CLASS_DIAGRAM);
    d.setName(diagramTitle);
    configureDiagramOrthogonal(d);

    Map<String, IShapeUIModel> shapes = new LinkedHashMap<>();
    Map<String, IModelElement> modelMap = new LinkedHashMap<>();
    Map<String, String> intendedNames = new LinkedHashMap<>();
    Map<String, IDiagramElement> relViewMap = new LinkedHashMap<>();
    Map<String, IModelElement> relModelMap = new LinkedHashMap<>();
    List<String[]> postHideList = new ArrayList<>();

    for (int i = 1; i < lines.size(); i++) {
      String line = lines.get(i);
      if (line.trim().isEmpty() || line.startsWith("#")) continue;
      String[] v = line.split("\t", -1);
      String rec = v[0];

      if ("PKG".equals(rec)) {
        // PKG \t key \t name \t x \t y \t w \t h \t hexColor \t parentKey \t stereotype
        String key = v[1];
        String name = unesc(v[2]);
        int x = Integer.parseInt(v[3]), y = Integer.parseInt(v[4]);
        int w = Integer.parseInt(v[5]), h = Integer.parseInt(v[6]);
        String hex = v.length > 7 ? v[7] : "";
        String parentKey = v.length > 8 ? v[8] : "";
        String stereo = v.length > 9 ? v[9] : "";

        IPackage pkg = factory.createPackage();
        if (!parentKey.isEmpty() && modelMap.containsKey(parentKey)) {
          modelMap.get(parentKey).addChild(pkg);
        } else {
          rootPkg.addChild(pkg);
        }
        pkg.setName(name);
        if (!stereo.isEmpty()) {
          for (String st : stereo.split(",")) {
            if (!st.trim().isEmpty()) pkg.addStereotype(st.trim());
          }
        }
        IShapeUIModel shape = (IShapeUIModel) dm.createDiagramElement(d, pkg);
        if (!parentKey.isEmpty() && shapes.containsKey(parentKey)) {
          shapes.get(parentKey).addChild(shape);
        }
        shape.setBounds(x, y, w, h);
        applyFill(shape, hex);
        shape.sendToBack();
        shape.resetCaption();
        shapes.put(key, shape);
        modelMap.put(key, pkg);
        intendedNames.put(key, name);

      } else if ("CLS".equals(rec)) {
        // CLS \t key \t name \t x \t y \t w \t h \t parentPkgKey \t abstract(0|1) \t stereotypesCsv \t hexColor \t hideMembers(0|1)
        String key = v[1];
        String name = unesc(v[2]);
        int x = Integer.parseInt(v[3]), y = Integer.parseInt(v[4]);
        int w = Integer.parseInt(v[5]), h = Integer.parseInt(v[6]);
        String parentKey = v.length > 7 ? v[7] : "";
        boolean isAbs = v.length > 8 && "1".equals(v[8]);
        String stereos = v.length > 9 ? v[9] : "";
        String hex = v.length > 10 ? v[10] : "";
        boolean hideMembers = v.length > 11 && "1".equals(v[11]);

        IClass cls = factory.createClass();
        if (!parentKey.isEmpty() && modelMap.containsKey(parentKey)) {
          modelMap.get(parentKey).addChild(cls);
        } else {
          rootPkg.addChild(cls);
        }
        cls.setName(name);
        cls.setAbstract(isAbs);
        if (!stereos.isEmpty()) {
          for (String st : stereos.split(",")) {
            if (!st.trim().isEmpty()) cls.addStereotype(st.trim());
          }
        }
        IClassUIModel shape = (IClassUIModel) dm.createDiagramElement(d, cls);
        if (!parentKey.isEmpty() && shapes.containsKey(parentKey)) {
          shapes.get(parentKey).addChild(shape);
        }
        shape.setBounds(x, y, w, h);
        shape.setShowOwnerOption(IClassUIModel.SHOW_OWNER_NONE);
        shape.setShowAttributesType(showTypes ? 1 : 0);
        shape.setShowOperationSignature(true);
        shape.setShowParameterNameInOperationSignature(showTypes);
        shape.setShowOperationsParameters(showTypes ? 1 : 0);
        shape.setShowOperationsReturnType(showTypes ? 1 : 0);
        shape.setShowEmptyCompartments(0);
        shape.setShowEllipsisForUnshownMembers(0);
        applyFill(shape, hex);
        shape.resetCaption();
        shapes.put(key, shape);
        modelMap.put(key, cls);
        intendedNames.put(key, name);
        if (hideMembers) {
          postHideList.add(new String[]{key});
        }

      } else if ("ATTR".equals(rec)) {
        // ATTR \t clsKey \t vis \t name \t type \t initVal \t static(0|1) \t derived(0|1)
        IClass cls = (IClass) modelMap.get(v[1]);
        if (cls == null) throw new IllegalArgumentException("Missing class for ATTR: " + v[1]);
        IAttribute attr = cls.createAttribute();
        attr.setVisibility(mapVisibility(v[2]));
        attr.setName(v[3]);
        if (v.length > 4 && !v[4].isEmpty()) attr.setType(v[4]);
        if (v.length > 5 && !v[5].isEmpty()) attr.setInitialValue(v[5]);
        if (v.length > 6 && "1".equals(v[6])) attr.setScope(IAttribute.SCOPE_CLASSIFIER);
        if (v.length > 7 && "1".equals(v[7])) attr.setDerived(true);

      } else if ("OP".equals(rec)) {
        // OP \t clsKey \t vis \t name \t returnType \t params(a:int;b:str) \t abstract(0|1) \t static(0|1)
        IClass cls = (IClass) modelMap.get(v[1]);
        if (cls == null) throw new IllegalArgumentException("Missing class for OP: " + v[1]);
        IOperation op = cls.createOperation();
        op.setVisibility(mapVisibility(v[2]));
        op.setName(v[3]);
        if (v.length > 4 && !v[4].isEmpty()) op.setReturnType(v[4]);
        if (v.length > 5 && !v[5].isEmpty()) {
          for (String pSpec : v[5].split(";")) {
            if (pSpec.trim().isEmpty()) continue;
            String[] pv = pSpec.split(":", 2);
            IParameter p = op.createParameter();
            p.setName(pv[0].trim());
            if (pv.length > 1 && !pv[1].trim().isEmpty()) p.setType(pv[1].trim());
          }
        }
        if (v.length > 6 && "1".equals(v[6])) op.setAbstract(true);
        if (v.length > 7 && "1".equals(v[7])) op.setScope(IOperation.SCOPE_CLASSIFIER);

      } else if ("ENUM".equals(rec)) {
        // ENUM \t clsKey \t literalName
        IClass cls = (IClass) modelMap.get(v[1]);
        if (cls == null) throw new IllegalArgumentException("Missing class for ENUM: " + v[1]);
        IEnumerationLiteral lit = cls.createEnumerationLiteral();
        lit.setName(v[2]);

      } else if ("REL".equals(rec)) {
        // REL \t relKey \t kind \t fromKey \t toKey \t label \t fromRole \t toRole \t fromMult \t toMult \t nav \t stereo \t points
        String relKey = v[1];
        String kind = v[2];
        String fromKey = v[3];
        String toKey = v[4];
        String label = v.length > 5 ? unesc(v[5]) : "";
        String fromRole = v.length > 6 ? unesc(v[6]) : "";
        String toRole = v.length > 7 ? unesc(v[7]) : "";
        String fromMult = v.length > 8 ? v[8] : "";
        String toMult = v.length > 9 ? v[9] : "";
        String nav = v.length > 10 ? v[10] : "";
        String stereo = v.length > 11 ? v[11] : "";
        Point[] pts = v.length > 12 ? parsePoints(v[12]) : null;

        if ("AssociationClass".equals(kind)) {
          IModelElement assocModel = relModelMap.get(fromKey);
          IDiagramElement assocView = relViewMap.get(fromKey);
          IModelElement clsModel = modelMap.get(toKey);
          IShapeUIModel clsShape = shapes.get(toKey);
          if (assocModel == null || clsModel == null) {
            throw new IllegalArgumentException("Missing AssociationClass endpoints: " + fromKey + " -> " + toKey);
          }
          IAssociationClass ac = factory.createAssociationClass();
          ac.setFrom(assocModel);
          ac.setTo(clsModel);
          IDiagramElement conn = dm.createConnector(d, ac, assocView, clsShape, pts);
          if (conn instanceof IConnectorUIModel) {
            IConnectorUIModel c = (IConnectorUIModel) conn;
            c.setConnectorStyle(IConnectorUIModel.CS_RECTI_LINEAR);
            c.setConnectorLineJumps(IConnectorUIModel.CLJ_ARC);
          }
          relViewMap.put(relKey, conn);
          relModelMap.put(relKey, ac);
          continue;
        }

        IModelElement fromModel = modelMap.get(fromKey);
        IModelElement toModel = modelMap.get(toKey);
        IShapeUIModel fromShape = shapes.get(fromKey);
        IShapeUIModel toShape = shapes.get(toKey);
        if (fromModel == null || toModel == null) {
          throw new IllegalArgumentException("Missing REL endpoints: " + fromKey + " -> " + toKey);
        }

        IModelElement relModel;
        if ("Association".equals(kind) || "Composition".equals(kind) || "Aggregation".equals(kind)) {
          IAssociation a = factory.createAssociation();
          a.setFrom(fromModel);
          a.setTo(toModel);
          if (!label.isEmpty()) a.setName(label);
          IAssociationEnd fEnd = (IAssociationEnd) a.getFromEnd();
          IAssociationEnd tEnd = (IAssociationEnd) a.getToEnd();
          if (!fromRole.isEmpty()) fEnd.setName(fromRole);
          if (!toRole.isEmpty()) tEnd.setName(toRole);
          if (!fromMult.isEmpty()) fEnd.setMultiplicity(fromMult);
          if (!toMult.isEmpty()) tEnd.setMultiplicity(toMult);
          if ("Composition".equals(kind)) {
            fEnd.setAggregationKind(IAssociationEnd.AGGREGATION_KIND_COMPOSITED);
          } else if ("Aggregation".equals(kind)) {
            fEnd.setAggregationKind(IAssociationEnd.AGGREGATION_KIND_SHARED);
          }
          if ("to".equals(nav)) {
            tEnd.setNavigable(IAssociationEnd.NAVIGABLE_NAVIGABLE);
          } else if ("both".equals(nav)) {
            fEnd.setNavigable(IAssociationEnd.NAVIGABLE_NAVIGABLE);
            tEnd.setNavigable(IAssociationEnd.NAVIGABLE_NAVIGABLE);
          }
          relModel = a;
        } else if ("Generalization".equals(kind)) {
          // VP Generalization: from = superclass (triangle end), to = subclass
          IGeneralization g = factory.createGeneralization();
          g.setFrom(fromModel);
          g.setTo(toModel);
          relModel = g;
        } else if ("Realization".equals(kind)) {
          // VP Realization: from = interface (triangle end), to = implementing class
          IRealization r = factory.createRealization();
          r.setFrom(fromModel);
          r.setTo(toModel);
          relModel = r;
        } else if ("Dependency".equals(kind)) {
          IDependency dep = factory.createDependency();
          dep.setFrom(fromModel);
          dep.setTo(toModel);
          if (!label.isEmpty()) dep.setName(label);
          if (!stereo.isEmpty()) {
            for (String st : stereo.split(",")) {
              if (!st.trim().isEmpty()) dep.addStereotype(st.trim());
            }
          }
          relModel = dep;
        } else {
          throw new IllegalArgumentException("Unsupported REL kind: " + kind);
        }

        IDiagramElement conn = dm.createConnector(d, relModel, fromShape, toShape, pts);
        if (conn instanceof IConnectorUIModel) {
          IConnectorUIModel c = (IConnectorUIModel) conn;
          c.setConnectorStyle(IConnectorUIModel.CS_RECTI_LINEAR);
          c.setConnectorLineJumps(IConnectorUIModel.CLJ_ARC);
          c.setConnectorLabelOrientation(IConnectorUIModel.CLO_HORIZONTAL_ONLY);
          c.setPaintThroughLabel(IDiagramUIModel.PAINT_CONNECTOR_THROUGH_LABEL_NO);
        }
        if (conn instanceof IAssociationUIModel) {
          IAssociationUIModel au = (IAssociationUIModel) conn;
          au.setShowFromRoleName(!fromRole.isEmpty());
          au.setShowToRoleName(!toRole.isEmpty());
          au.setShowFromMultiplicity(!fromMult.isEmpty());
          au.setShowToMultiplicity(!toMult.isEmpty());
          au.setShowDirection(false);
        }
        conn.resetCaption();
        relViewMap.put(relKey, conn);
        relModelMap.put(relKey, relModel);
      }
    }

    // Apply hideMembers for compact summary boxes
    for (String[] item : postHideList) {
      IClassUIModel cv = (IClassUIModel) shapes.get(item[0]);
      IClass c = (IClass) cv.getModelElement();
      cv.setHiddenAttributeModels(c.toAttributeArray());
      cv.setHiddenOperationModels(c.toOperationArray());
      cv.setShowAttributeType(IClassUIModel.ATTR_SHOW_TYPE_NONE);
      cv.setShowOperationType(IClassUIModel.OP_SHOW_TYPE_NONE);
      cv.setShowEmptyCompartments(0);
      cv.setShowEllipsisForUnshownMembers(0);
      cv.resetCaption();
    }

    // If measureOnly, fitSize every class shape so VP computes exact text dimensions
    if (measureOnly) {
      for (Map.Entry<String, IShapeUIModel> entry : shapes.entrySet()) {
        if (entry.getValue() instanceof IClassUIModel) {
          entry.getValue().fitSize();
        }
      }
    }

    dm.openDiagram(d);

    Timer finishTimer = new Timer(1200, ev -> {
      try {
        for (Map.Entry<String, String> ne : intendedNames.entrySet()) {
          IModelElement me = modelMap.get(ne.getKey());
          IShapeUIModel sh = shapes.get(ne.getKey());
          if (me != null) me.setName(ne.getValue());
          if (sh != null) sh.resetCaption();
        }
        if (measureOnly) {
          List<String> out = new ArrayList<>();
          for (Map.Entry<String, IShapeUIModel> entry : shapes.entrySet()) {
            IShapeUIModel s = entry.getValue();
            if (s instanceof IClassUIModel) {
              s.fitSize();
              out.add(entry.getKey() + "\t" + s.getWidth() + "\t" + s.getHeight());
            }
          }
          Files.write(WORK.resolve("measured_" + exportBase + ".tsv"), out, StandardCharsets.UTF_8);
          writeDone("MEASURE_CLASS " + exportBase);
        } else {
          for (IShapeUIModel s : shapes.values()) {
            if (s instanceof IPackageUIModel) s.sendToBack();
          }
          saveAndExport(app, d, exportBase, saveVppPath);
          writeDone("BUILD_CLASS " + exportBase);
        }
      } catch (Throwable ex) {
        writeError(ex);
      } finally {
        busy = false;
      }
    });
    finishTimer.setRepeats(false);
    finishTimer.start();
  }

  void buildErdDiagram(List<String> lines, String[] header) throws Exception {
    // header: BUILD_ERD \t exportBase \t diagramTitle \t modelPkgName \t saveVppPath \t measureOnly(0|1)
    String exportBase = header[1];
    String diagramTitle = header[2];
    String modelPkgName = header[3];
    String saveVppPath = header.length > 4 ? header[4] : "";
    boolean measureOnly = header.length > 5 && "1".equals(header[5]);

    ApplicationManager app = ApplicationManager.instance();
    IProject project = app.getProjectManager().getProject();
    DiagramManager dm = app.getDiagramManager();
    IModelElementFactory factory = IModelElementFactory.instance();

    deleteExistingDiagramAndPackage(project, diagramTitle, modelPkgName);

    IPackage rootPkg = factory.createPackage();
    rootPkg.setName(modelPkgName);

    IERDiagramUIModel d = (IERDiagramUIModel) dm.createDiagram(DiagramManager.DIAGRAM_TYPE_ENTITY_RELATIONSHIP_DIAGRAM);
    d.setName(diagramTitle);
    configureDiagramOrthogonal(d);
    try { d.setShowColumnTypes(true); } catch (Throwable ignored) {}
    try { d.setAlignColumnProperties(true); } catch (Throwable ignored) {}
    try { d.setShowExtraColumnProperties(true); } catch (Throwable ignored) {}
    try { d.setPointForeignKeyEndToColumn(false); } catch (Throwable ignored) {}
    try { d.setDataModel(IDBTable.DATA_MODEL_PHYSICAL); } catch (Throwable ignored) {}

    Map<String, IDBTableUIModel> tableShapes = new LinkedHashMap<>();
    Map<String, IDBTable> tables = new LinkedHashMap<>();
    Map<String, String> tableIntendedNames = new LinkedHashMap<>();
    Map<String, Map<String, IDBColumn>> tableCols = new LinkedHashMap<>();

    for (int i = 1; i < lines.size(); i++) {
      String line = lines.get(i);
      if (line.trim().isEmpty() || line.startsWith("#")) continue;
      String[] v = line.split("\t", -1);
      String rec = v[0];

      if ("TBL".equals(rec)) {
        // TBL \t key \t tableName \t x \t y \t w \t h \t hexColor
        String key = v[1];
        String name = unesc(v[2]);
        int x = Integer.parseInt(v[3]), y = Integer.parseInt(v[4]);
        int w = Integer.parseInt(v[5]), h = Integer.parseInt(v[6]);
        String hex = v.length > 7 ? v[7] : "";

        IDBTable tbl = factory.createDBTable();
        rootPkg.addChild(tbl);
        tbl.setName(name);
        tbl.setDataModel(IDBTable.DATA_MODEL_PHYSICAL);

        IDBTableUIModel shape = (IDBTableUIModel) dm.createDiagramElement(d, tbl);
        shape.setBounds(x, y, w, h);
        shape.setShowColumnsMode(IDBTableUIModel.SHOW_COLUMNS_MODE_SHOW_ALL);
        applyFill(shape, hex);
        shape.resetCaption();
        tableShapes.put(key, shape);
        tables.put(key, tbl);
        tableIntendedNames.put(key, name);
        tableCols.put(key, new LinkedHashMap<>());

      } else if ("COL".equals(rec)) {
        // COL \t tblKey \t colName \t typeName \t length \t scale \t pk(0|1) \t nullable(0|1) \t unique(0|1) \t defaultVal
        String tblKey = v[1];
        IDBTable tbl = tables.get(tblKey);
        if (tbl == null) throw new IllegalArgumentException("Missing table for COL: " + tblKey);
        String colName = v[2];
        String typeName = v[3];
        int len = (v.length > 4 && !v[4].isEmpty()) ? Integer.parseInt(v[4]) : 0;
        int scale = (v.length > 5 && !v[5].isEmpty()) ? Integer.parseInt(v[5]) : 0;
        boolean pk = v.length > 6 && "1".equals(v[6]);
        boolean nullable = v.length > 7 && "1".equals(v[7]);
        boolean unique = v.length > 8 && "1".equals(v[8]);
        String defVal = v.length > 9 ? v[9] : "";

        IDBColumn col = tbl.createDBColumn();
        col.setName(colName);
        if (!col.setType(typeName, len, scale)) {
          col.setTypeName(typeName);
          if (len > 0) col.setLength(len);
          if (scale > 0) col.setScale(scale);
        }
        col.setPrimaryKey(pk);
        col.setNullable(pk ? false : nullable);
        col.setUnique(unique);
        if (!defVal.isEmpty()) col.setDefaultValue(defVal);
        tableCols.get(tblKey).put(colName, col);

      } else if ("FK".equals(rec)) {
        // FK \t fkKey \t parentTblKey \t childTblKey \t parentColName \t childColName \t identifying(0|1) \t subtype(0|1) \t fromMult \t toMult \t fromPhrase \t toPhrase \t fkName \t points
        String parentKey = v[2];
        String childKey = v[3];
        String parentColName = v[4];
        String childColName = v[5];
        boolean identifying = v.length > 6 && "1".equals(v[6]);
        boolean subtype = v.length > 7 && "1".equals(v[7]);
        String fromMult = v.length > 8 ? v[8] : "1";
        String toMult = v.length > 9 ? v[9] : "0..*";
        String fromPhrase = v.length > 10 ? unesc(v[10]) : "";
        String toPhrase = v.length > 11 ? unesc(v[11]) : "";
        String fkName = v.length > 12 ? unesc(v[12]) : "";
        Point[] pts = v.length > 13 ? parsePoints(v[13]) : null;

        IDBTable parentTbl = tables.get(parentKey);
        IDBTable childTbl = tables.get(childKey);
        if (parentTbl == null || childTbl == null) {
          throw new IllegalArgumentException("Missing FK tables: " + parentKey + " -> " + childKey);
        }
        IDBColumn parentCol = tableCols.get(parentKey).get(parentColName);
        IDBColumn childCol = tableCols.get(childKey).get(childColName);
        if (parentCol == null || childCol == null) {
          throw new IllegalArgumentException("Missing FK columns: " + parentKey + "." + parentColName + " -> " + childKey + "." + childColName);
        }

        Set<IDBColumn> beforeCols = new HashSet<>(Arrays.asList(childTbl.toDBColumnArray()));

        IDBForeignKey fk = factory.createDBForeignKey();
        fk.setFrom(parentTbl);
        fk.setTo(childTbl);
        fk.setIdentifying(identifying);
        fk.setSubtype(subtype);
        if (!fromMult.isEmpty()) fk.setFromMultiplicity(fromMult);
        if (!toMult.isEmpty()) fk.setToMultiplicity(toMult);
        if (!fromPhrase.isEmpty()) fk.setFromPhrase(fromPhrase);
        if (!toPhrase.isEmpty()) fk.setToPhrase(toPhrase);
        if (!fkName.isEmpty()) fk.setName(fkName);

        // Remove any duplicate FK columns auto-generated by VP when setTo() is called
        for (IDBColumn c : childTbl.toDBColumnArray()) {
          if (!beforeCols.contains(c)) {
            try { childTbl.removeDBColumn(c); c.delete(); } catch (Throwable ignored) {}
          }
        }

        IDBForeignKeyConstraint fkc = factory.createDBForeignKeyConstraint();
        fkc.setForeignKey(fk);
        fkc.setRefColumn(parentCol);
        childCol.addForeignKeyConstraint(fkc);

        IDiagramElement conn = dm.createConnector(d, fk, tableShapes.get(parentKey), tableShapes.get(childKey), pts);
        if (conn instanceof IConnectorUIModel) {
          IConnectorUIModel c = (IConnectorUIModel) conn;
          c.setConnectorStyle(IConnectorUIModel.CS_RECTI_LINEAR);
          c.setConnectorLineJumps(IConnectorUIModel.CLJ_ARC);
          c.setConnectorLabelOrientation(IConnectorUIModel.CLO_HORIZONTAL_ONLY);
          c.setPaintThroughLabel(IDiagramUIModel.PAINT_CONNECTOR_THROUGH_LABEL_NO);
        }
        conn.resetCaption();
      }
    }

    if (measureOnly) {
      for (IDBTableUIModel s : tableShapes.values()) {
        s.fitSize();
      }
    }

    dm.openDiagram(d);

    Timer finishTimer = new Timer(1200, ev -> {
      try {
        for (Map.Entry<String, String> ne : tableIntendedNames.entrySet()) {
          IDBTable t = tables.get(ne.getKey());
          IDBTableUIModel s = tableShapes.get(ne.getKey());
          if (t != null) t.setName(ne.getValue());
          if (s != null) s.resetCaption();
        }
        if (measureOnly) {
          List<String> out = new ArrayList<>();
          for (Map.Entry<String, IDBTableUIModel> entry : tableShapes.entrySet()) {
            IDBTableUIModel s = entry.getValue();
            s.fitSize();
            out.add(entry.getKey() + "\t" + s.getWidth() + "\t" + s.getHeight());
          }
          Files.write(WORK.resolve("measured_" + exportBase + ".tsv"), out, StandardCharsets.UTF_8);
          writeDone("MEASURE_ERD " + exportBase);
        } else {
          saveAndExport(app, d, exportBase, saveVppPath);
          writeDone("BUILD_ERD " + exportBase);
        }
      } catch (Throwable ex) {
        writeError(ex);
      } finally {
        busy = false;
      }
    });
    finishTimer.setRepeats(false);
    finishTimer.start();
  }

  void buildUmlDiagram(List<String> lines, String[] header) throws Exception {
    // header: BUILD_UML \t exportBase \t diagramTypeConst \t diagramTitle \t modelPkgName \t saveVppPath
    String exportBase = header[1];
    String diagTypeConst = header[2];
    String diagramTitle = header[3];
    String modelPkgName = header[4];
    String saveVppPath = header.length > 5 ? header[5] : "";

    ApplicationManager app = ApplicationManager.instance();
    IProject project = app.getProjectManager().getProject();
    DiagramManager dm = app.getDiagramManager();
    IModelElementFactory factory = IModelElementFactory.instance();

    deleteExistingDiagramAndPackage(project, diagramTitle, modelPkgName);

    IPackage rootPkg = factory.createPackage();
    rootPkg.setName(modelPkgName);

    String vpDiagType = (String) DiagramManager.class.getField("DIAGRAM_TYPE_" + diagTypeConst).get(null);
    IDiagramUIModel d = dm.createDiagram(vpDiagType);
    d.setName(diagramTitle);
    configureDiagramOrthogonal(d);

    Map<String, IShapeUIModel> shapes = new LinkedHashMap<>();
    Map<String, IModelElement> modelMap = new LinkedHashMap<>();
    Map<String, String> intendedNames = new LinkedHashMap<>();
    Map<String, IActivityPartition> partitions = new LinkedHashMap<>();
    Map<String, IActivitySwimlane2CompartmentUIModel> laneCells = new LinkedHashMap<>();
    IActivitySwimlane2 swimlane = null;
    IActivitySwimlane2NewUIModel laneShape = null;
    List<String> partitionIds = new ArrayList<>();
    List<String> cellIds = new ArrayList<>();
    Map<String, IInteractionOperand> operandMap = new LinkedHashMap<>();

    for (int i = 1; i < lines.size(); i++) {
      String line = lines.get(i);
      if (line.trim().isEmpty() || line.startsWith("#")) continue;
      String[] v = line.split("\t", -1);
      String rec = v[0];

      if ("SWIMLANE".equals(rec)) {
        // SWIMLANE \t x \t y \t w \t h
        swimlane = factory.createActivitySwimlane2();
        rootPkg.addChild(swimlane);
        laneShape = (IActivitySwimlane2NewUIModel) dm.createDiagramElement(d, swimlane);
        laneShape.setBounds(Integer.parseInt(v[1]), Integer.parseInt(v[2]), Integer.parseInt(v[3]), Integer.parseInt(v[4]));
        laneShape.sendToBack();
      } else if ("LANE".equals(rec)) {
        // LANE \t key \t name \t x \t y \t w \t h
        String key = v[1], name = unesc(v[2]);
        int x = Integer.parseInt(v[3]), y = Integer.parseInt(v[4]), w = Integer.parseInt(v[5]), h = Integer.parseInt(v[6]);
        IActivityPartition p = factory.createActivityPartition();
        swimlane.addVerticalPartition(p);
        swimlane.addChild(p);
        p.setName(name);
        partitions.put(key, p);
        IActivityPartitionHeaderUIModel ph = (IActivityPartitionHeaderUIModel) dm.createDiagramElement(d, p);
        ph.setHorizontal(false);
        ph.setSwimlane(laneShape);
        laneShape.addChild(ph);
        ph.setBounds(x, y, w, 38);
        ph.resetCaption();
        partitionIds.add(ph.getId());
        IActivitySwimlane2CompartmentUIModel cell = (IActivitySwimlane2CompartmentUIModel) dm.createDiagramElement(
            d, IShapeTypeConstants.SHAPE_TYPE_ACTIVITY_SWIMLANE2_COMPARTMENT);
        cell.setVerticalPartitionId(ph.getId());
        laneShape.addChild(cell);
        cell.setBounds(x, y + 38, w, h - 38);
        laneCells.put(key, cell);
        cellIds.add(cell.getId());
      } else if ("FRAG".equals(rec)) {
        // FRAG \t opKey \t operator(OPT|LOOP|ALT|BREAK) \t guard \t x \t y \t w \t h [\t guard2 \t splitYOffset]
        String opKey = v[1];
        String opType = v[2];
        String guard1 = unesc(v[3]);
        int x = Integer.parseInt(v[4]), y = Integer.parseInt(v[5]), w = Integer.parseInt(v[6]), h = Integer.parseInt(v[7]);
        String guard2 = v.length > 8 ? unesc(v[8]) : "";
        int splitOff = (v.length > 9 && !v[9].isEmpty()) ? Integer.parseInt(v[9]) : h / 2;

        ICombinedFragment frag = factory.createCombinedFragment();
        String opConst = (String) ICombinedFragment.class.getField("INTERACTION_OPERATOR_" + opType).get(null);
        frag.setInteractionOperator(opConst);
        ((IInteractionDiagramUIModel) d).getRootFrame(true).addChild(frag);
        for (IShapeUIModel sh : shapes.values()) {
          if (sh.getModelElement() instanceof IInteractionLifeLine) {
            frag.addCoveredLifeLine((IInteractionLifeLine) sh.getModelElement());
          }
        }
        IShapeUIModel fs = (IShapeUIModel) dm.createDiagramElement(d, frag);
        fs.setBounds(x, y, w, h);

        IInteractionOperand op1 = factory.createInteractionOperand();
        IInteractionConstraint ic1 = factory.createInteractionConstraint();
        ic1.setConstraint(guard1);
        ic1.setName(guard1);
        op1.setGuard(ic1);
        frag.addOperand(op1);
        operandMap.put(opKey, op1);

        int op1H = guard2.isEmpty() ? (h - 28) : (splitOff - 28);
        IShapeUIModel os1 = (IShapeUIModel) dm.createDiagramElement(d, op1);
        fs.addChild(os1);
        os1.setBounds(x + 4, y + 24, w - 8, Math.max(30, op1H));
        os1.resetCaption();

        if (!guard2.isEmpty()) {
          IInteractionOperand op2 = factory.createInteractionOperand();
          IInteractionConstraint ic2 = factory.createInteractionConstraint();
          ic2.setConstraint(guard2);
          ic2.setName(guard2);
          op2.setGuard(ic2);
          frag.addOperand(op2);
          operandMap.put(opKey + "_2", op2);
          IShapeUIModel os2 = (IShapeUIModel) dm.createDiagramElement(d, op2);
          fs.addChild(os2);
          os2.setBounds(x + 4, y + splitOff, w - 8, Math.max(30, h - splitOff - 4));
          os2.resetCaption();
        }
        fs.resetCaption();
      } else if ("NODE".equals(rec)) {
        // NODE \t key \t vpType \t name \t x \t y \t w \t h \t parentOrLane \t stereo
        String key = v[1], vpType = v[2], name = unesc(v[3]);
        int x = Integer.parseInt(v[4]), y = Integer.parseInt(v[5]), w = Integer.parseInt(v[6]), h = Integer.parseInt(v[7]);
        String parentKey = v.length > 8 ? v[8] : "";
        String stereo = v.length > 9 ? v[9] : "";

        IModelElement m = (IModelElement) IModelElementFactory.class.getMethod("create" + vpType).invoke(factory);
        if ("InteractionLifeLine".equals(vpType)) {
          ((IInteractionDiagramUIModel) d).getRootFrame(true).addChild(m);
        } else if (!parentKey.isEmpty() && partitions.containsKey(parentKey)) {
          swimlane.addChild(m);
          partitions.get(parentKey).addContainedElement(m);
        } else if (!parentKey.isEmpty() && modelMap.containsKey(parentKey)) {
          modelMap.get(parentKey).addChild(m);
        } else {
          rootPkg.addChild(m);
        }
        m.setName(name);
        if (!stereo.isEmpty()) {
          try {
            m.getClass().getMethod("addStereotype", String.class).invoke(m, stereo);
          } catch (Throwable ignored) {}
        }
        IShapeUIModel s = (IShapeUIModel) dm.createDiagramElement(d, m);
        if (!parentKey.isEmpty() && laneCells.containsKey(parentKey)) {
          laneCells.get(parentKey).addChild(s);
        } else if (!parentKey.isEmpty() && shapes.containsKey(parentKey)) {
          shapes.get(parentKey).addChild(s);
        }
        s.setBounds(x, y, w, h);
        if ("System".equals(vpType) || "Package".equals(vpType) || "Node".equals(vpType)) {
          s.sendToBack();
        }
        s.resetCaption();
        shapes.put(key, s);
        modelMap.put(key, m);
        intendedNames.put(key, name);
      } else if ("EDGE".equals(rec)) {
        // EDGE \t key \t vpType \t fromKey \t toKey \t label \t guardOrMsgKind \t seqNumOrOpKey \t points \t captionBounds
        String key = v[1], vpType = v[2], fk = v[3], tk = v[4];
        String label = v.length > 5 ? unesc(v[5]) : "";
        String extra = v.length > 6 ? unesc(v[6]) : "";
        String seqOrOp = v.length > 7 ? v[7] : "";
        Point[] pts = v.length > 8 ? parsePoints(v[8]) : null;
        String capBounds = v.length > 9 ? v[9] : "";

        IModelElement fromM = modelMap.get(fk), toM = modelMap.get(tk);
        IShapeUIModel fromS = shapes.get(fk), toS = shapes.get(tk);
        if (fromM == null || toM == null) {
          throw new IllegalArgumentException("Missing EDGE endpoints: " + fk + " -> " + tk);
        }
        IModelElement rel = (IModelElement) IModelElementFactory.class.getMethod("create" + vpType).invoke(factory);
        ((IRelationship) rel).setFrom(fromM);
        ((IRelationship) rel).setTo(toM);
        if (!label.isEmpty()) rel.setName(label);

        if (rel instanceof IControlFlow && !extra.isEmpty()) {
          ((IControlFlow) rel).setGuard(extra);
        }
        if (rel instanceof IMessage) {
          IMessage msg = (IMessage) rel;
          ((IInteractionDiagramUIModel) d).getRootFrame(true).addChild(msg);
          if (!seqOrOp.isEmpty()) {
            String[] sp = seqOrOp.split("@", 2);
            if (!sp[0].isEmpty()) msg.setSequenceNumber(sp[0]);
            if (sp.length > 1 && operandMap.containsKey(sp[1])) {
              operandMap.get(sp[1]).addMessage(msg);
            }
          }
          if ("reply".equals(extra)) {
            msg.setActionType(factory.createActionTypeReturn());
          } else {
            msg.setActionType(factory.createActionTypeCall());
          }
          msg.setAsynchronous("async".equals(extra));
        }

        IDiagramElement conn = dm.createConnector(d, rel, fromS, toS, pts);
        if (conn instanceof IConnectorUIModel) {
          IConnectorUIModel c = (IConnectorUIModel) conn;
          if (!"Message".equals(vpType)) {
            c.setConnectorStyle(IConnectorUIModel.CS_RECTI_LINEAR);
            c.setConnectorLineJumps(IConnectorUIModel.CLJ_ARC);
          }
          c.setConnectorLabelOrientation(IConnectorUIModel.CLO_HORIZONTAL_ONLY);
          c.setPaintThroughLabel(IDiagramUIModel.PAINT_CONNECTOR_THROUGH_LABEL_NO);
        }
        conn.resetCaption();
        if (!capBounds.isEmpty()) {
          String[] cb = capBounds.split(",");
          conn.getCaptionUIModel().setBounds(Integer.parseInt(cb[0]), Integer.parseInt(cb[1]), Integer.parseInt(cb[2]), Integer.parseInt(cb[3]));
        }
      }
    }

    if (laneShape != null) {
      laneShape.setVerticalPartitionIds(partitionIds.toArray(new String[0]));
      laneShape.setHorizontalPartitionIds(new String[0]);
      laneShape.setCompartmentIds(cellIds.toArray(new String[0]));
    }

    dm.openDiagram(d);

    Timer finishTimer = new Timer(1200, ev -> {
      try {
        for (Map.Entry<String, String> ne : intendedNames.entrySet()) {
          IModelElement me = modelMap.get(ne.getKey());
          IShapeUIModel sh = shapes.get(ne.getKey());
          if (me != null) me.setName(ne.getValue());
          if (sh != null) sh.resetCaption();
        }
        saveAndExport(app, d, exportBase, saveVppPath);
        writeDone("BUILD_UML " + exportBase);
      } catch (Throwable ex) {
        writeError(ex);
      } finally {
        busy = false;
      }
    });
    finishTimer.setRepeats(false);
    finishTimer.start();
  }

  void saveAndExport(ApplicationManager app, IDiagramUIModel d, String exportBase, String saveVppPath) throws Exception {
    if (saveVppPath != null && !saveVppPath.isEmpty()) {
      File target = new File(saveVppPath);
      if (target.getParentFile() != null) target.getParentFile().mkdirs();
      app.getProjectManager().saveProjectAs(target);
    } else {
      app.getProjectManager().saveProject();
    }

    Path outDir = currentExportDir;
    Files.createDirectories(outDir);

    ExportDiagramAsImageOption pngOpt = new ExportDiagramAsImageOption(ExportDiagramAsImageOption.IMAGE_TYPE_PNG);
    pngOpt.setScale(2);
    app.getModelConvertionManager().exportDiagramAsImage(d, outDir.resolve(exportBase + ".png").toFile(), pngOpt);

    try {
      ExportDiagramAsImageOption svgOpt = new ExportDiagramAsImageOption(ExportDiagramAsImageOption.IMAGE_TYPE_SVG);
      app.getModelConvertionManager().exportDiagramAsImage(d, outDir.resolve(exportBase + ".svg").toFile(), svgOpt);
    } catch (Throwable ignored) {}

    try {
      ExportDiagramAsImageOption pdfOpt = new ExportDiagramAsImageOption(ExportDiagramAsImageOption.IMAGE_TYPE_PDF);
      app.getModelConvertionManager().exportDiagramAsImage(d, outDir.resolve(exportBase + ".pdf").toFile(), pdfOpt);
    } catch (Throwable ignored) {}
  }

  void runAudit(String outPath) throws Exception {
    ApplicationManager app = ApplicationManager.instance();
    IProject p = app.getProjectManager().getProject();
    List<String> out = new ArrayList<>();
    for (IDiagramUIModel d : p.toDiagramArray()) {
      out.add("DIAGRAM\t" + d.getId() + "\t" + d.getType() + "\t" + d.getName() + "\t" + d.toDiagramElementArray().length);
      for (IDiagramElement el : d.toDiagramElementArray()) {
        String mtype = el.getModelElement() == null ? "NONE" : el.getModelElement().getModelType();
        String mname = (el.getModelElement() == null || el.getModelElement().getName() == null) ? "" : el.getModelElement().getName().replace("\n", " ");
        if (el instanceof IShapeUIModel) {
          IShapeUIModel s = (IShapeUIModel) el;
          out.add("SHAPE\t" + d.getName() + "\t" + mtype + "\t" + mname + "\t" + s.getX() + "\t" + s.getY() + "\t" + s.getWidth() + "\t" + s.getHeight());
        } else if (el instanceof IConnectorUIModel) {
          IConnectorUIModel c = (IConnectorUIModel) el;
          Point[] pts = c.getPoints();
          int npts = pts == null ? 0 : pts.length;
          out.add("CONN\t" + d.getName() + "\t" + mtype + "\t" + mname + "\tpts=" + npts);
        }
      }
    }
    Files.write(Paths.get(outPath), out, StandardCharsets.UTF_8);
  }
}
