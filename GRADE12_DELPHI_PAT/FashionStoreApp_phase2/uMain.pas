unit uMain;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs,
  Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.Grids, Vcl.DBGrids,
  Vcl.Imaging.jpeg, Vcl.Imaging.pngimage,
  uUser, uItem, uSizeOption, uDataModule, Data.DB;

type
  TfrmMain = class(TForm)
    pnlTop: TPanel;
    lblTitle: TLabel;
    cboSort: TComboBox;
    cboCategory: TComboBox;
    btnFilter: TButton;
    btnCart: TButton;
    btnAdmin: TButton;
    btnAbout: TButton;
    btnLogout: TButton;
    dbgItems: TDBGrid;
    lblWelcome: TLabel;
    btnAddToCart: TButton;
    edtQty: TEdit;
    lblQty: TLabel;
    cboSize: TComboBox;
    lblSize: TLabel;
    pnlImage: TPanel;
    lblImageHint: TLabel;
    imgSelected: TImage;
    memItemDetails: TMemo;
    procedure FormCreate(Sender: TObject);
    procedure btnFilterClick(Sender: TObject);
    procedure dbgItemsCellClick(Column: TColumn);
    procedure btnCartClick(Sender: TObject);
    procedure btnAdminClick(Sender: TObject);
    procedure btnAboutClick(Sender: TObject);
    procedure btnLogoutClick(Sender: TObject);
    procedure btnAddToCartClick(Sender: TObject);
  private
    FCurrentUser: TUser;   // TUser object for whoever is logged in
    function GetCategoryName(iCategoryID: Integer): String;
    function GetCategoryIDByName(sCategoryName: String): Integer;
    procedure DisplayItem;
    function GetSelectedItem: TItem;
  public
    procedure SetCurrentUser(oUser: TUser);
  end;

var
  frmMain: TfrmMain;

implementation

{$R *.dfm}

uses uCart, uAdmin, uAboutUs, uLogin;

procedure TfrmMain.FormCreate(Sender: TObject);
begin
  btnFilterClick(Self);
end;

procedure TfrmMain.SetCurrentUser(oUser: TUser);
begin
  FCurrentUser := oUser;
  lblWelcome.Caption := 'Welcome, ' + oUser.GetFullName;

  btnAdmin.Visible := UpperCase(Trim(oUser.GetUserRole)) = 'ADMIN';
end;

// Look up one category name by going through tblCategories record by record
function TfrmMain.GetCategoryName(iCategoryID: Integer): String;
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

// The categories in cboCategory are typed using the object inspector
//  so this looks up the matching CategoryID by going through
// tblCategories record by record
function TfrmMain.GetCategoryIDByName(sCategoryName: String): Integer;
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

procedure TfrmMain.btnFilterClick(Sender: TObject);
var
  sSql: String;
  sCategoryName: String;
begin
  sSql := 'SELECT * FROM tblItems';
  if cboCategory.ItemIndex <= 0 then
  begin
    // "All Categories"/ nothing is selected, so nothing happens
  end
  else
  begin
    sCategoryName := cboCategory.Items[cboCategory.ItemIndex];

      sSql := sSql + ' WHERE CategoryID = ' + IntToStr(GetCategoryIDByName(sCategoryName));
  end;

  if cboSort.ItemIndex = 1 then
    sSql := sSql + ' ORDER BY ItemName DESC'
  else
    sSql := sSql + ' ORDER BY ItemName ASC';
  with dmMain do
  begin
    if qryItems.Active then
      qryItems.Close;
    qryItems.SQL.Text := sSql;
    qryItems.Open;
  end;

  DisplayItem;
end;


procedure TfrmMain.dbgItemsCellClick(Column: TColumn);
begin
  DisplayItem;
end;

// Build a TItem from the row currently selected in the grid
function TfrmMain.GetSelectedItem: TItem;
begin
  with dmMain do
    Result := TItem.Create(qryItems['ItemID'], qryItems['CategoryID'], qryItems['Price'],
      qryItems['ItemName'], GetCategoryName(qryItems['CategoryID']),
      VarToStr(qryItems['Description']), VarToStr(qryItems['ImagePath']));
end;

// Show the picture and details of the item currently selected in the grid
procedure TfrmMain.DisplayItem;
var
  oItem: TItem;          // TItem object for the row that was clicked
  sImagePath: String;
  sPath: String;         // full path to the picture
begin
  imgSelected.Picture := nil;
  lblImageHint.Visible := True;
    memItemDetails.Lines.Clear;
  cboSize.ItemIndex := -1;
  if (not dmMain.qryItems.Active) or dmMain.qryItems.IsEmpty then
    Exit;

  oItem := GetSelectedItem;
  memItemDetails.Lines.Add(oItem.GetItemName);
  memItemDetails.Lines.Add(oItem.GetCategoryName + #9 + 'R ' + FloatToStr(oItem.GetPrice));

  memItemDetails.Lines.Add(oItem.GetDescription);

  sImagePath := Trim(oItem.GetImagePath);
  if sImagePath <> '' then
  begin
    sPath := ExtractFilePath(ParamStr(0)) + 'PICS\' + sImagePath;
    if FileExists(sPath) then
    begin
      imgSelected.Picture.LoadFromFile(sPath);
      lblImageHint.Visible := False;
    end
    else
    begin
      lblImageHint.Visible := True;
    end;
  end;
end;

// Add the selected item, size and quantity to the cart
procedure TfrmMain.btnAddToCartClick(Sender: TObject);
var
  oItem: TItem;              // TItem object for the selected item
  oSizeOption: TSizeOption;  // TSizeOption object for the chosen size and its stock
  iQty: Integer;             // how many the customer wants
  sSizeName: String;
  bFoundSize: Boolean;       // does this item actually have that size?
  iExistingQty: Integer;     // qty already in the cart for this item+size
  bFoundExisting: Boolean;   // is it already in the cart?
begin
  if (not dmMain.qryItems.Active) or dmMain.qryItems.IsEmpty then
  begin
    ShowMessage('Please select an item first.');
    Exit;
  end;
  if cboSize.ItemIndex < 0 then
  begin
    ShowMessage('Please select a size.');
    Exit;
  end;

  iQty := StrToInt(edtQty.Text);
  if iQty <= 0 then
  begin
    ShowMessage('Please enter a valid quantity.');
    Exit;
  end;
  oItem := GetSelectedItem;
  sSizeName := cboSize.Items[cboSize.ItemIndex];

  // Look up this size for this item in tblItemSizes, record by record
  bFoundSize := False;
    oSizeOption := TSizeOption.Create(sSizeName, 0);
  with dmMain do
  begin
    qryItemSizes.SQL.Text := 'SELECT * FROM tblItemSizes';
    qryItemSizes.Open;
    qryItemSizes.First;
    while not qryItemSizes.Eof do
    begin
      if (qryItemSizes['ItemID'] = oItem.GetItemID) and
         (UpperCase(qryItemSizes['Size']) = UpperCase(sSizeName)) then
      begin
        bFoundSize := True;
        oSizeOption := TSizeOption.Create(sSizeName, qryItemSizes['StockQty']);
        Break;
      end;
      qryItemSizes.Next;
    end;
    qryItemSizes.Close;
  end;

  if (not bFoundSize) or (oSizeOption.GetStockQty <= 0) then
  begin
    ShowMessage('This size is not available for this item.');
    Exit;
  end;

  if iQty > oSizeOption.GetStockQty then
  begin
    ShowMessage('Only ' + IntToStr(oSizeOption.GetStockQty) + ' left in that size.');
    Exit;
  end;
  bFoundExisting := False;
  with dmMain do
  begin
    // Go through the cart record by record. If this user already has this item
    // in this size,this change that record instead of adding a new one.
    qryCart.SQL.Text := 'SELECT * FROM tblCart';
      qryCart.Open;
    qryCart.First;
    while not qryCart.Eof do
    begin
      if (qryCart['UserID'] = FCurrentUser.GetUserID) and
         (qryCart['ItemID'] = oItem.GetItemID) and
         (UpperCase(qryCart['Size']) = UpperCase(sSizeName)) then
      begin
        bFoundExisting := True;
        Break;
      end;
      qryCart.Next;
    end;

    if bFoundExisting then
    begin
      iExistingQty := qryCart['Quantity'];
      qryCart.Edit;
      qryCart['Quantity'] := iExistingQty + iQty;
      qryCart.Post;
    end
    else
    begin
      qryCart.Append;
      qryCart['UserID'] := FCurrentUser.GetUserID;
      qryCart['ItemID'] := oItem.GetItemID;
      qryCart['Size'] := sSizeName;
      qryCart['Quantity'] := iQty;
      qryCart['DateAdded'] := Now;
      qryCart.Post;
    end;
    qryCart.Close;
  end;

  ShowMessage('Added ' + IntToStr(iQty) + ' x ' + oItem.GetItemName + ' (' + sSizeName + ') to your cart.');
end;

procedure TfrmMain.btnCartClick(Sender: TObject);
begin
  frmCart.SetCurrentUser(FCurrentUser);
  frmCart.ShowModal;
  btnFilterClick(Self);
end;

procedure TfrmMain.btnAdminClick(Sender: TObject);
begin
  frmAdmin.ShowModal;
  btnFilterClick(Self);
end;

procedure TfrmMain.btnAboutClick(Sender: TObject);
begin
  frmAboutUs.ShowModal;
end;

procedure TfrmMain.btnLogoutClick(Sender: TObject);
begin
  Hide;
  // Shows the login screen again, If the person logs in again, come back
  // to the form, if they cancel instead, close the whole program.
  if frmLogin.ShowModal = mrOk then
    Show
  else
    Close;
end;

end.
