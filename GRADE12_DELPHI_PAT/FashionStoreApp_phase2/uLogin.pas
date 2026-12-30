unit uLogin;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs,
  Vcl.StdCtrls, Vcl.ExtCtrls, Vcl.ComCtrls,
  uUser, uDataModule;

type
  TfrmLogin = class(TForm)
    pnlHeader: TPanel;
    lblTitle: TLabel;
    PageControl1: TPageControl;
    tsLogin: TTabSheet;
    tsRegister: TTabSheet;
    lblLoginEmail: TLabel;
    edtLoginEmail: TEdit;
    lblLoginPass: TLabel;
    edtLoginPass: TEdit;
    btnLogin: TButton;
    lblRegName: TLabel;
    edtRegName: TEdit;
    lblRegEmail: TLabel;
    edtRegEmail: TEdit;
    lblRegPass: TLabel;
    edtRegPass: TEdit;
    lblRegConfirm: TLabel;
    edtRegConfirm: TEdit;
    btnRegister: TButton;
    procedure btnLoginClick(Sender: TObject);
    procedure btnRegisterClick(Sender: TObject);
  private
  public
  end;

var
  frmLogin: TfrmLogin;

implementation

{$R *.dfm}

uses uMain;


procedure TfrmLogin.btnLoginClick(Sender: TObject);
var
  sEmail, sPassword: String;
  iUserID: Integer;
  sFullName, sUserRole: String;
  bFound: Boolean;
  oUser: TUser;   // TUser object built when the login details match
begin
  sEmail := Trim(edtLoginEmail.Text);
  sPassword := edtLoginPass.Text;
    bFound := False;
  iUserID := 0;
  sFullName := '';

  sUserRole := '';

  if (sEmail = '') or (sPassword = '') then
  begin
    ShowMessage('Please enter both email and password.');
    Exit;
  end;
  with dmMain do
  begin
    qryUsers.SQL.Text := 'SELECT * FROM tblUsers';
    qryUsers.Open;
      qryUsers.First;
    while not qryUsers.Eof do
    begin
      if (UpperCase(Trim(qryUsers['Email'])) = UpperCase(sEmail)) and
         (Trim(qryUsers['Password']) = sPassword) then
      begin
        bFound := True;
        iUserID := qryUsers['UserID'];
        sFullName := qryUsers['FullName'];

        sUserRole := qryUsers['UserRole'];
        Break;
      end;
      qryUsers.Next;
    end;
    qryUsers.Close;
  end;

  if not bFound then
  begin
    ShowMessage('Invalid email or password.');
    Exit;
  end;
  oUser := TUser.Create(iUserID, sFullName, sEmail, sUserRole);

  frmMain.SetCurrentUser(oUser);
  frmMain.Show;
  ModalResult := mrOk;
end;

procedure TfrmLogin.btnRegisterClick(Sender: TObject);
var
  sFullName, sEmail, sPassword, sConfirm: String;
  bFound: Boolean;
begin
  bFound := False;
    sFullName := Trim(edtRegName.Text); // trim removes spaces
  sEmail := Trim(edtRegEmail.Text);
  sPassword := edtRegPass.Text;  //we don't use trim on the password because space
  sConfirm := edtRegConfirm.Text; //counts as a character
  if sFullName = '' then
  begin
    ShowMessage('Please enter your full name.');
    Exit;
  end;

  if (Pos('@', sEmail) = 0) or (Pos('.', sEmail) = 0) then
  begin
    ShowMessage('Please enter a valid email address.');
    Exit;
  end;
  if Length(sPassword) < 6 then
  begin
    ShowMessage('Password must be at least 6 characters.');
    Exit;
  end;

  if sPassword <> sConfirm then
  begin
    ShowMessage('Passwords do not match.');
    Exit;
  end;

  with dmMain do
  begin
    qryUsers.SQL.Text := 'SELECT * FROM tblUsers';
      qryUsers.Open;
    qryUsers.First;
    while not qryUsers.Eof do
    begin
      if UpperCase(Trim(qryUsers['Email'])) = UpperCase(sEmail) then
      begin
        bFound := True;
        Break;
      end;
      qryUsers.Next;
    end;

    if bFound then
    begin
      qryUsers.Close;
      ShowMessage('An account with that email already exists.');
      Exit;
    end;
    qryUsers.Append;
    qryUsers['FullName'] := sFullName;
    qryUsers['Email'] := sEmail;

    qryUsers['Password'] := sPassword;
    qryUsers['UserRole'] := 'Customer';
    qryUsers['DateJoined'] := Now;
    qryUsers.Post;
    qryUsers.Close;
  end;

  ShowMessage('Account created! You can now log in.');
  PageControl1.ActivePage := tsLogin;
  edtLoginEmail.Text := sEmail;
end;

end.
