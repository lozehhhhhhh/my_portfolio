unit uAdmin;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs,
  Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.Grids, Vcl.DBGrids,
  uItem, uDataModule, Data.DB;

type
  TfrmAdmin = class(TForm)
    pnlTop: TPanel;
    lblTitle: TLabel;
    dbgAdminItems: TDBGrid;
    lblName: TLabel;
    edtName: TEdit;
    lblCategory: TLabel;
    cboCategory: TComboBox;
    lblDescription: TLabel;
    memDescription: TMemo;
    lblPrice: TLabel;
    edtPrice: TEdit;
    lblImage: TLabel;
    edtImage: TEdit;
    btnAdd: TButton;
    btnUpdate: TButton;
    btnDelete: TButton;
    btnClear: TButton;
    btnClose: TButton;
    lblSizesHeader: TLabel;
    dbgSizes: TDBGrid;
    lblSizeName: TLabel;
    edtSizeName: TEdit;
    lblSizeStock: TLabel;
    edtSizeStock: TEdit;
    btnAddSize: TButton;
    btnUpdateSize: TButton;
    btnDeleteSize: TButton;
    procedure FormShow(Sender: TObject);
    procedure btnAddClick(Sender: TObject);
    procedure btnUpdateClick(Sender: TObject);
    procedure btnDeleteClick(Sender: TObject);
    procedure btnClearClick(Sender: TObject);
    procedure btnAddSizeClick(Sender: TObject);
    procedure btnUpdateSizeClick(Sender: TObject);
    procedure btnDeleteSizeClick(Sender: TObject);
    procedure dbgAdminItemsCellClick(Column: TColumn);
    procedure dbgSizesCellClick(Column: TColumn);
  private
    FSelectedItemID: Integer;   // ItemID of the row picked in the item grid
    function GetCategoryName(iCategoryID: Integer): String;
    function GetCategoryIDByName(sCategoryName: String): Integer;
    procedure RefreshItemList;
    procedure RefreshAllSizes;
    procedure DisplayItem;
    procedure DisplaySize;
    procedure ClearFields;
  public
  end;

var
  frmAdmin: TfrmAdmin;

implementation

{$R *.dfm}

procedure TfrmAdmin.FormShow(Sender: TObject);
begin
  ClearFields;
  RefreshItemList;
  RefreshAllSizes;
end;


procedure TfrmAdmin.dbgAdminItemsCellClick(Column: TColumn);
begin
  DisplayItem;
end;

procedure TfrmAdmin.dbgSizesCellClick(Column: TColumn);
begin
  DisplaySize;
end;

// Look up one category name by going through tblCategories record by record
function TfrmAdmin.GetCategoryName(iCategoryID: Integer): String;
begin
  Result := '';
  with dmMain do
  begin
    qryLookup.SQL.Text := 'SELECT * FROM tblCategories';
      qryLookup.Open;
    qryLookup.First;
    while not qryLookup.Eof do
    begin
      if qryLookup['CategoryID'] = iCategoryID then
      begin
        Result := qryLookup['CategoryName'];

        Break;
      end;
      qryLookup.Next;
    end;
    qryLookup.Close;
  end;
end;

// The categories in cboCategory are typed using the Object inspector
//  so this looks up the matching CategoryID by going through
// tblCategories record by record
function TfrmAdmin.GetCategoryIDByName(sCategoryName: String): Integer;
begin
  Result := 0;
  with dmMain do
  begin
    qryLookup.SQL.Text := 'SELECT * FROM tblCategories';
    qryLookup.Open;
    qryLookup.First;
    while not qryLookup.Eof do
    begin
      if qryLookup['CategoryName'] = sCategoryName then
      begin
        Result := qryLookup['CategoryID'];
        Break;
      end;
      qryLookup.Next;
    end;
    qryLookup.Close;
  end;
end;

// Load every item into the grid
procedure TfrmAdmin.RefreshItemList;
begin
  with dmMain do
  begin
    if qryAdminItems.Active then
      qryAdminItems.Close;
    qryAdminItems.SQL.Text := 'SELECT * FROM tblItems ORDER BY ItemName';
    qryAdminItems.Open;
  end;
  DisplayItem;
end;

  // Loads every size, for every item, in one grid,Joins tblItems and
// tblItemSizes so the item's name shows up
 // with its sizes instead of just the ItemID number.
procedure TfrmAdmin.RefreshAllSizes;
begin
  with dmMain do
  begin
    if qryItemSizes.Active then
      qryItemSizes.Close;
    qryItemSizes.SQL.Text :=
      'SELECT tblItems.ItemName, tblItemSizes.ID, tblItemSizes.[Size], tblItemSizes.StockQty ' +
      'FROM tblItems, tblItemSizes ' +
      'WHERE tblItems.ItemID = tblItemSizes.ItemID ' +
      'ORDER BY tblItems.ItemName, tblItemSizes.[Size]';
    qryItemSizes.Open;
  end;
  DisplaySize;
end;

// Show the details of the item that's currently selected in the grid
procedure TfrmAdmin.DisplayItem;
var
  oItem: TItem;   // TItem object built from the selected grid row
begin
  if (not dmMain.qryAdminItems.Active) or dmMain.qryAdminItems.IsEmpty then
  begin
    FSelectedItemID := 0;
    Exit;
  end;
  with dmMain do
    oItem := TItem.Create(qryAdminItems['ItemID'], qryAdminItems['CategoryID'], qryAdminItems['Price'],
      qryAdminItems['ItemName'], GetCategoryName(qryAdminItems['CategoryID']),
      VarToStr(qryAdminItems['Description']), VarToStr(qryAdminItems['ImagePath']));
  FSelectedItemID := oItem.GetItemID;
  edtName.Text := oItem.GetItemName;
  memDescription.Text := oItem.GetDescription;
  edtPrice.Text := CurrToStr(oItem.GetPrice);
  edtImage.Text := oItem.GetImagePath;
  cboCategory.ItemIndex := cboCategory.Items.IndexOf(oItem.GetCategoryName);
end;

// Show the details of the size currently selected in the grid
procedure TfrmAdmin.DisplaySize;
begin

  if (not dmMain.qryItemSizes.Active) or dmMain.qryItemSizes.IsEmpty then
  begin
    edtSizeName.Clear;
    edtSizeStock.Clear;
    Exit;

  end;

  edtSizeName.Text := dmMain.qryItemSizes['Size'];
  edtSizeStock.Text := IntToStr(dmMain.qryItemSizes['StockQty']);
end;

// Add a new item with Append and direct field assignment
procedure TfrmAdmin.btnAddClick(Sender: TObject);
var
  sName, sDescription, sImage: String;
  iCategoryID: Integer;
  rPrice: Currency;
begin

  sName := Trim(edtName.Text);
  sDescription := memDescription.Text;
  sImage := Trim(edtImage.Text);
  if sName = '' then
  begin

    ShowMessage('Item name is required.');
    Exit;
  end;

  if cboCategory.ItemIndex < 0 then
  begin
    ShowMessage('Please select a category.');
    Exit;

  end;

  rPrice := StrToCurr(edtPrice.Text);
    iCategoryID := GetCategoryIDByName(cboCategory.Items[cboCategory.ItemIndex]);
  with dmMain do
  begin
    if qryAdminItems.Active then
      qryAdminItems.Close;
    qryAdminItems.SQL.Text := 'SELECT * FROM tblItems';
    qryAdminItems.Open;
    qryAdminItems.Append;
    qryAdminItems['ItemName'] := sName;
    qryAdminItems['CategoryID'] := iCategoryID;
    qryAdminItems['Description'] := sDescription;
    qryAdminItems['Price'] := rPrice;
    qryAdminItems['ImagePath'] := sImage;
    qryAdminItems.Post;
    FSelectedItemID := qryAdminItems['ItemID'];

    qryAdminItems.Close;
  end;

  ShowMessage('Item added. Now add at least one size below before it can be sold.');
  RefreshItemList;
end;

// Update the selected item...loop to the right record, then Edit n
procedure TfrmAdmin.btnUpdateClick(Sender: TObject);
var
  sName, sDescription, sImage: String;
  iCategoryID: Integer;
  rPrice: Currency;
begin

  sName := Trim(edtName.Text);
  sDescription := memDescription.Text;
  sImage := Trim(edtImage.Text);
  if FSelectedItemID = 0 then
  begin
    ShowMessage('Please select an item to update.');
    Exit;
  end;

  if sName = '' then
  begin
    ShowMessage('Item name is required.');
    Exit;

  end;

  if cboCategory.ItemIndex < 0 then
  begin
    ShowMessage('Please select a category.');
    Exit;
  end;
  rPrice := StrToCurr(edtPrice.Text);
  iCategoryID := GetCategoryIDByName(cboCategory.Items[cboCategory.ItemIndex]);
  with dmMain do
  begin
    if qryAdminItems.Active then
      qryAdminItems.Close;
    qryAdminItems.SQL.Text := 'SELECT * FROM tblItems';
    qryAdminItems.Open;
    qryAdminItems.First;
    while not qryAdminItems.Eof do
    begin
      if qryAdminItems['ItemID'] = FSelectedItemID then
      begin
        qryAdminItems.Edit;
        qryAdminItems['ItemName'] := sName;
        qryAdminItems['CategoryID'] := iCategoryID;
        qryAdminItems['Description'] := sDescription;
        qryAdminItems['Price'] := rPrice;
        qryAdminItems['ImagePath'] := sImage;
        qryAdminItems.Post;
        Break;
      end;

      qryAdminItems.Next;
    end;
    qryAdminItems.Close;
  end;
  ShowMessage('Item updated.');
  RefreshItemList;
end;

// Delete the selected item and all of its sizes
procedure TfrmAdmin.btnDeleteClick(Sender: TObject);
begin
  if FSelectedItemID = 0 then
  begin
    ShowMessage('Please select an item to delete.');
    Exit;
  end;

  if MessageDlg('Delete this item (and all its sizes) permanently?', mtConfirmation, [mbYes, mbNo], 0) <> mrYes then
    Exit;
  with dmMain do
  begin
    // First go through tblItemSizes and delete every size of this item
    if qryItemSizes.Active then
      qryItemSizes.Close;
      qryItemSizes.SQL.Text := 'SELECT * FROM tblItemSizes';
    qryItemSizes.Open;
    qryItemSizes.First;
    while not qryItemSizes.Eof do
    begin
      if qryItemSizes['ItemID'] = FSelectedItemID then
        qryItemSizes.Delete
      else
        qryItemSizes.Next;
    end;
    qryItemSizes.Close;
    // Then go through tblItems and delete the item
    if qryAdminItems.Active then
      qryAdminItems.Close;
    qryAdminItems.SQL.Text := 'SELECT * FROM tblItems';
    qryAdminItems.Open;
    qryAdminItems.First;
    while not qryAdminItems.Eof do
    begin
      if qryAdminItems['ItemID'] = FSelectedItemID then
      begin
        qryAdminItems.Delete;
        Break;
      end;
      qryAdminItems.Next;
    end;
    qryAdminItems.Close;
  end;
  RefreshItemList;
  RefreshAllSizes;
  ClearFields;
end;

procedure TfrmAdmin.ClearFields;
begin
  FSelectedItemID := 0;
  edtName.Clear;
  memDescription.Clear;
  edtPrice.Clear;
  edtImage.Clear;
end;

procedure TfrmAdmin.btnClearClick(Sender: TObject);
begin
  ClearFields;
end;

// Add a new size for the item currently selected
procedure TfrmAdmin.btnAddSizeClick(Sender: TObject);
var
  iStock: Integer;
  sSizeName: String;
  bFound: Boolean;
begin
  sSizeName := Trim(edtSizeName.Text);
  if FSelectedItemID = 0 then
  begin
    ShowMessage('Please select an item first.');
    Exit;
  end;
  if sSizeName = '' then
  begin
    ShowMessage('Please enter a size (e.g. S, M, L, XL).');
    Exit;
  end;
  iStock := StrToInt(edtSizeStock.Text);
  if iStock < 0 then
  begin
    ShowMessage('Please enter a valid whole number (0 or more).');
    Exit;
  end;
  // Check whether this item already has that size
  bFound := False;
  with dmMain do
  begin
    if qryItemSizes.Active then
      qryItemSizes.Close;
    qryItemSizes.SQL.Text := 'SELECT * FROM tblItemSizes';
    qryItemSizes.Open;
    qryItemSizes.First;
    while not qryItemSizes.Eof do
    begin
      if (qryItemSizes['ItemID'] = FSelectedItemID) and (UpperCase(qryItemSizes['Size']) = UpperCase(sSizeName)) then
      begin
        bFound := True;
        Break;
      end;
      qryItemSizes.Next;
    end;
    if bFound then
    begin
      qryItemSizes.Close;
      ShowMessage('This item already has that size. Use Update Size instead.');
      Exit;
    end;
    qryItemSizes.Append;
    qryItemSizes['ItemID'] := FSelectedItemID;
    qryItemSizes['Size'] := sSizeName;
    qryItemSizes['StockQty'] := iStock;
    qryItemSizes.Post;
    qryItemSizes.Close;
  end;
  RefreshAllSizes;
end;

// Update the size currently selected in the grid
procedure TfrmAdmin.btnUpdateSizeClick(Sender: TObject);
var
  iStock, iRowID: Integer;
  sSizeName: String;
begin
  sSizeName := Trim(edtSizeName.Text);
  if (not dmMain.qryItemSizes.Active) or dmMain.qryItemSizes.IsEmpty then
  begin
    ShowMessage('Click on a row in the sizes grid to choose which size to update.');
    Exit;
  end;
  if sSizeName = '' then
  begin
    ShowMessage('Please enter a size (e.g. S, M, L, XL).');
    Exit;
  end;
  iStock := StrToInt(edtSizeStock.Text);
  if iStock < 0 then
  begin
    ShowMessage('Please enter a valid whole number (0 or more).');
    Exit;
  end;
  iRowID := dmMain.qryItemSizes['ID'];
  with dmMain do
  begin
    qryItemSizes.Close;
    qryItemSizes.SQL.Text := 'SELECT * FROM tblItemSizes';
    qryItemSizes.Open;
    qryItemSizes.First;
    while not qryItemSizes.Eof do
    begin
      if qryItemSizes['ID'] = iRowID then
      begin
        qryItemSizes.Edit;
        qryItemSizes['Size'] := sSizeName;
        qryItemSizes['StockQty'] := iStock;
        qryItemSizes.Post;
        Break;
      end;
      qryItemSizes.Next;
    end;
    qryItemSizes.Close;
  end;
  RefreshAllSizes;
end;

// Delete the size currently selected in the grid
procedure TfrmAdmin.btnDeleteSizeClick(Sender: TObject);
var
  iRowID: Integer;
begin
  if (not dmMain.qryItemSizes.Active) or dmMain.qryItemSizes.IsEmpty then
  begin
    ShowMessage('Click on a row in the sizes grid to choose which size to delete.');
    Exit;
  end;
  if MessageDlg('Delete this size?', mtConfirmation, [mbYes, mbNo], 0) <> mrYes then
    Exit;
  iRowID := dmMain.qryItemSizes['ID'];
  with dmMain do
  begin
    qryItemSizes.Close;
    qryItemSizes.SQL.Text := 'SELECT * FROM tblItemSizes';
    qryItemSizes.Open;
    qryItemSizes.First;
    while not qryItemSizes.Eof do
    begin
      if qryItemSizes['ID'] = iRowID then
      begin
        qryItemSizes.Delete;
        Break;
      end;
      qryItemSizes.Next;
    end;
    qryItemSizes.Close;
  end;
  RefreshAllSizes;
end;

end.
