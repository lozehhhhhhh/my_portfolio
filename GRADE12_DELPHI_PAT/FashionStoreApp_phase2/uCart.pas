unit uCart;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs,
  Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.Grids,
  uUser, uDataModule;

type
  TfrmCart = class(TForm)
    pnlTop: TPanel;
    lblTitle: TLabel;
    sgCart: TStringGrid;
    lblTotal: TLabel;
    btnUpdateQty: TButton;
    edtNewQty: TEdit;
    btnRemove: TButton;
    btnCheckout: TButton;
    btnClose: TButton;
    procedure FormShow(Sender: TObject);
    procedure btnUpdateQtyClick(Sender: TObject);
    procedure btnRemoveClick(Sender: TObject);
    procedure btnCheckoutClick(Sender: TObject);
  private
    FCurrentUser: TUser;   // TUser object for a user logged in
    arrCartIDs: array[1..100] of Integer;   // CartID for each grid row
    FLineCount: Integer;
    procedure RefreshList;
    function GetSelectedCartID: Integer;
  public
    procedure SetCurrentUser(oUser: TUser);
  end;

var
  frmCart: TfrmCart;

implementation

{$R *.dfm}

uses uMain, uCheckout;

procedure TfrmCart.SetCurrentUser(oUser: TUser);
begin
  FCurrentUser := oUser;
end;

procedure TfrmCart.FormShow(Sender: TObject);
begin
  RefreshList;
end;

// Go through tblCart record by record. For every line that belongs to this
// user, go through tblItems record by record to find the item name and price.
procedure TfrmCart.RefreshList;
var
  iRow, iQty: Integer;
  sItemName: String;
  rPrice, rTotal: Currency;
begin
  sgCart.RowCount := 2;
  sgCart.Cells[0, 0] := 'Item';
    sgCart.Cells[1, 0] := 'Size';
  sgCart.Cells[2, 0] := 'Qty';
  sgCart.Cells[3, 0] := 'Unit Price';

  sgCart.Cells[4, 0] := 'Line Total';
  sgCart.Rows[1].Clear;
  iRow := 0;

  rTotal := 0;
  with dmMain do
  begin
    qryCart.SQL.Text := 'SELECT * FROM tblCart';
    qryCart.Open;
    qryCart.First;
    while not qryCart.Eof do
    begin
      if qryCart['UserID'] = FCurrentUser.GetUserID then
      begin
        sItemName := '';
        rPrice := 0;
        qryLookup.SQL.Text := 'SELECT * FROM tblItems';
        qryLookup.Open;
        qryLookup.First;
        while not qryLookup.Eof do
        begin
          if qryLookup['ItemID'] = qryCart['ItemID'] then
          begin
            sItemName := qryLookup['ItemName'];
            rPrice := qryLookup['Price'];
            Break;
          end;
          qryLookup.Next;
        end;
        qryLookup.Close;
        iQty := qryCart['Quantity'];
        Inc(iRow);
        arrCartIDs[iRow] := qryCart['CartID'];
        if sgCart.RowCount < iRow + 1 then
          sgCart.RowCount := iRow + 1;
        sgCart.Cells[0, iRow] := sItemName;
        sgCart.Cells[1, iRow] := qryCart['Size'];
        sgCart.Cells[2, iRow] := IntToStr(iQty);
        sgCart.Cells[3, iRow] := 'R ' + FloatToStr(rPrice);
        sgCart.Cells[4, iRow] := 'R ' + FloatToStr(rPrice * iQty);
        rTotal := rTotal + (rPrice * iQty);
      end;
      qryCart.Next;
    end;
    qryCart.Close;
  end;
  FLineCount := iRow;
  if FLineCount > 0 then
    sgCart.Row := 1;
  lblTotal.Caption := 'Grand Total: R ' + FloatToStr(rTotal);
end;

// Work out which cart record the selected row belongs to
function TfrmCart.GetSelectedCartID: Integer;
begin
  Result := 0;
  if (FLineCount > 0) and (sgCart.Row >= 1) and (sgCart.Row <= FLineCount) then
    Result := arrCartIDs[sgCart.Row];
end;

procedure TfrmCart.btnUpdateQtyClick(Sender: TObject);
var
  iNewQty, iCartID: Integer;
begin
  iCartID := GetSelectedCartID;
  if iCartID = 0 then
  begin
    ShowMessage('Please select a cart line first.');
      Exit;
  end;

  iNewQty := StrToInt(edtNewQty.Text);
  with dmMain do
  begin
    qryCart.SQL.Text := 'SELECT * FROM tblCart';
    qryCart.Open;
    qryCart.First;
    while not qryCart.Eof do
    begin
      if qryCart['CartID'] = iCartID then
      begin
        if iNewQty <= 0 then
          qryCart.Delete
        else
        begin
          qryCart.Edit;
          qryCart['Quantity'] := iNewQty;
          qryCart.Post;
        end;
        Break;
      end;
      qryCart.Next;
    end;
    qryCart.Close;
  end;
  RefreshList;
end;

procedure TfrmCart.btnRemoveClick(Sender: TObject);
var
  iCartID: Integer;
begin
  iCartID := GetSelectedCartID;
  if iCartID = 0 then
  begin
    ShowMessage('Please select a cart line first.');
    Exit;
  end;
  with dmMain do
  begin
    qryCart.SQL.Text := 'SELECT * FROM tblCart';
    qryCart.Open;
    qryCart.First;
    while not qryCart.Eof do
    begin
      if qryCart['CartID'] = iCartID then
      begin
        qryCart.Delete;
        Break;
      end;
      qryCart.Next;
    end;
    qryCart.Close;
  end;
  RefreshList;
end;

procedure TfrmCart.btnCheckoutClick(Sender: TObject);
begin
  if FLineCount = 0 then
  begin
    ShowMessage('Your cart is empty.');
    Exit;
  end;
  frmCheckout.SetCurrentUser(FCurrentUser);
  if frmCheckout.ShowModal = mrOk then
  begin
    RefreshList;
    Close;
  end;
end;

end.
