unit uCheckout;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs,
  Vcl.StdCtrls, Vcl.ExtCtrls,
  uUser, uDataModule;

type
  TfrmCheckout = class(TForm)
    pnlTop: TPanel;
    lblTitle: TLabel;
    lblAddress: TLabel;
    memAddress: TMemo;
    lblSummary: TLabel;
    memSummary: TMemo;
    lblTotal: TLabel;
    btnPlaceOrder: TButton;
    btnCancel: TButton;
    procedure FormShow(Sender: TObject);
    procedure btnPlaceOrderClick(Sender: TObject);
  private
    FCurrentUser: TUser;   // TUser object for a user logged in
    function GetCartTotal: Currency;
    function GetItemName(iItemID: Integer): String;
    function GetItemPrice(iItemID: Integer): Currency;
  public
    procedure SetCurrentUser(oUser: TUser);
  end;

var
  frmCheckout: TfrmCheckout;

const
  RECEIPT_FOLDER = 'Receipts\';

implementation

{$R *.dfm}

uses uMain;

procedure TfrmCheckout.SetCurrentUser(oUser: TUser);
begin
  FCurrentUser := oUser;
end;

// Look up one item name by going through tblItems record by record
function TfrmCheckout.GetItemName(iItemID: Integer): String;
begin
  Result := '';
  with dmMain do
  begin
    qryLookup.SQL.Text := 'SELECT * FROM tblItems';
    qryLookup.Open;
    qryLookup.First;
    while not qryLookup.Eof do
    begin
      if qryLookup['ItemID'] = iItemID then
      begin
        Result := qryLookup['ItemName'];
        Break;
      end;
      qryLookup.Next;
    end;
    qryLookup.Close;
  end;
end;

// Look up one item price by going through tblItems record by record
function TfrmCheckout.GetItemPrice(iItemID: Integer): Currency;
begin
  Result := 0;
  with dmMain do
  begin
    qryLookup.SQL.Text := 'SELECT * FROM tblItems';
    qryLookup.Open;
    qryLookup.First;
    while not qryLookup.Eof do
    begin
      if qryLookup['ItemID'] = iItemID then
      begin
        Result := qryLookup['Price'];
        Break;
      end;
      qryLookup.Next;
    end;
    qryLookup.Close;
  end;
end;

// Add up the cart lines that belong to this user
function TfrmCheckout.GetCartTotal: Currency;
begin
  Result := 0;
  with dmMain do
  begin
    qryCart.SQL.Text := 'SELECT * FROM tblCart';
    qryCart.Open;
    qryCart.First;
    while not qryCart.Eof do
    begin
      if qryCart['UserID'] = FCurrentUser.GetUserID then
        Result := Result + (qryCart['Quantity'] * GetItemPrice(qryCart['ItemID']));
      qryCart.Next;
    end;
    qryCart.Close;
  end;
end;

procedure TfrmCheckout.FormShow(Sender: TObject);
var
  iQty: Integer;
  rPrice: Currency;
  sItemName: String;
begin
  memSummary.Lines.Clear;
  with dmMain do
  begin
    qryCart.SQL.Text := 'SELECT * FROM tblCart';
      qryCart.Open;
    qryCart.First;
    while not qryCart.Eof do
    begin
      if qryCart['UserID'] = FCurrentUser.GetUserID then
      begin
        sItemName := GetItemName(qryCart['ItemID']);
        rPrice := GetItemPrice(qryCart['ItemID']);

        iQty := qryCart['Quantity'];
        memSummary.Lines.Add(IntToStr(iQty) + ' x ' + sItemName + ' (' + qryCart['Size'] + ')  -  R ' +
          FloatToStr(rPrice * iQty));
      end;
      qryCart.Next;
    end;
    qryCart.Close;
  end;
  lblTotal.Caption := 'Total: R ' + FloatToStr(GetCartTotal);
end;

//steps: 1. Add the order record, 2. readthe new OrderID, 3. go through the cart
// line by line adding order items and taking stock off, 4. write the receipt,
// 5. delete this user's cart lines.
procedure TfrmCheckout.btnPlaceOrderClick(Sender: TObject);
var
  iOrderID: Integer;
  tReceiptFile: TextFile;
  sReceiptPath, sAddress, sSize, sItemName: String;
  rTotal, rPrice: Currency;
  iItemID, iQty: Integer;
begin
  sAddress := Trim(memAddress.Text);
  if sAddress = '' then
  begin
    ShowMessage('Please enter a delivery address.');
    Exit;
  end;

  rTotal := GetCartTotal;
  if rTotal <= 0 then
  begin
    ShowMessage('Your cart is empty.');
    Exit;
  end;
  with dmMain do
  begin
    qryOrders.SQL.Text := 'SELECT * FROM tblOrders';
      qryOrders.Open;
    qryOrders.Append;
    qryOrders['UserID'] := FCurrentUser.GetUserID;
    qryOrders['OrderDate'] := Now;
    qryOrders['DeliveryAddress'] := sAddress;
    qryOrders['TotalAmount'] := rTotal;
    qryOrders['OrderStatus'] := 'Placed';
    qryOrders.Post;
    iOrderID := qryOrders['OrderID'];
    qryOrders.Close;

    if not DirectoryExists(RECEIPT_FOLDER) then
      ForceDirectories(RECEIPT_FOLDER);
    sReceiptPath := RECEIPT_FOLDER + 'Order_' + IntToStr(iOrderID) + '.txt';
    AssignFile(tReceiptFile, sReceiptPath);
    Rewrite(tReceiptFile);
    Writeln(tReceiptFile, '========================================');     //creating receipt
    Writeln(tReceiptFile, '         CROWN COLLECTIVE - RECEIPT');
    Writeln(tReceiptFile, '======================================');
    Writeln(tReceiptFile, 'Order #     : ', iOrderID);
    Writeln(tReceiptFile, 'Date        : ', DateTimeToStr(Now));
    Writeln(tReceiptFile, 'Customer    : ', FCurrentUser.GetFullName);
    Writeln(tReceiptFile, 'Deliver to  : ', sAddress);
    Writeln(tReceiptFile, '---------------------------------------');

    qryCart.SQL.Text := 'SELECT * FROM tblCart';
    qryCart.Open;
    qryCart.First;
    while not qryCart.Eof do
    begin
      if qryCart['UserID'] = FCurrentUser.GetUserID then
      begin
        iItemID := qryCart['ItemID'];
        sSize := qryCart['Size'];
        iQty := qryCart['Quantity'];
        sItemName := GetItemName(iItemID);
        rPrice := GetItemPrice(iItemID);
        qryOrderItems.SQL.Text := 'SELECT * FROM tblOrderItems';
        qryOrderItems.Open;
        qryOrderItems.Append;
        qryOrderItems['OrderID'] := iOrderID;
        qryOrderItems['ItemID'] := iItemID;

        qryOrderItems['Quantity'] := iQty;
        qryOrderItems['UnitPrice'] := rPrice;
        qryOrderItems.Post;
        qryOrderItems.Close;

        // Take the stock off by finding that size record with a loop
        qryItemSizes.SQL.Text := 'SELECT * FROM tblItemSizes';
        qryItemSizes.Open;
        qryItemSizes.First;
        while not qryItemSizes.Eof do
        begin
          if (qryItemSizes['ItemID'] = iItemID) and (UpperCase(qryItemSizes['Size']) = UpperCase(sSize)) then
          begin
            qryItemSizes.Edit;
            qryItemSizes['StockQty'] := qryItemSizes['StockQty'] - iQty;
            qryItemSizes.Post;
            Break;
          end;
          qryItemSizes.Next;
        end;
        qryItemSizes.Close;

        Writeln(tReceiptFile, IntToStr(iQty) + ' x ' + sItemName + ' (' + sSize + ')  R ' + FloatToStr(rPrice * iQty));
      end;
      qryCart.Next;
    end;
    qryCart.Close;

    Writeln(tReceiptFile, '----------------------------------------');
    Writeln(tReceiptFile, 'TOTAL: R ', FloatToStr(rTotal));
    Writeln(tReceiptFile, '========================================');
    Writeln(tReceiptFile, 'Thank you for shopping with us!');
    CloseFile(tReceiptFile);

    // Empty this user's cart
    qryCart.SQL.Text := 'SELECT * FROM tblCart';
    qryCart.Open;
    qryCart.First;
    while not qryCart.Eof do
    begin
      if qryCart['UserID'] = FCurrentUser.GetUserID then
        qryCart.Delete
      else
        qryCart.Next;
    end;
    qryCart.Close;
  end;
  ShowMessage('Order #' + IntToStr(iOrderID) + ' placed successfully! A receipt has been saved to the Receipts folder.');
  ModalResult := mrOk;
end;

end.
